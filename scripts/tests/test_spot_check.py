"""Tests for make-skill's spot_check.py (#94) and record_results.py --spot-check."""
import hashlib
import importlib.util
import io
import json
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "skills/make-skill/scripts"


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


spot = load("spot_check")
rec = load("record_results")


class SpotCheck(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.skill = self.tmp / "skills/demo"
        (self.skill / "evals").mkdir(parents=True)
        (self.skill / "SKILL.md").write_text("x")
        cases = [{"id": i, "name": f"c{i}", "prompt": f"do {i}", "assertions": ["a0", "a1"], "role": "discriminating"} for i in range(3)]
        (self.skill / "evals/evals.json").write_text(json.dumps({"evals": cases}))
        self.runs = self.tmp / "out/runs"
        for i in range(3):
            for side in spot.SIDES:
                for n in range(1, 4):
                    self.make_run(f"c{i}/{side}/run-{n}", [True, side == "with_skill"])

    def make_run(self, name, passes):
        repo = self.tmp / "repos" / name
        repo.mkdir(parents=True)
        (repo / "kept.txt").write_text("same")
        subprocess.run("git init -q && git add -A && git -c user.name=t -c user.email=t@t commit -qm base", shell=True, cwd=repo, check=True)
        files = {"kept.txt": hashlib.sha256(b"same").hexdigest()}
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True).stdout.strip()
        (repo / "made.txt").write_text("written")
        d = self.runs / name
        d.mkdir(parents=True)
        (d / "baseline.json").write_text(json.dumps({"repo": str(repo), "commit": commit, "files": files}))
        (d / "reply.md").write_text("a reply")
        (d / "log.jsonl").write_text(json.dumps({"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "Write", "input": {"file_path": f"{repo}/made.txt"}},
            {"type": "tool_use", "name": "Skill", "input": {"skill": "eval-under-test:demo"}}]}}))
        (d / "grading.json").write_text(json.dumps({"assertion_results": [
            {"text": f"a{i}", "passed": p, "evidence": "rec"} for i, p in enumerate(passes)]}))
        (d / "timing.json").write_text(json.dumps({"total_tokens": 10, "duration_ms": 1000}))

    def test_packet_is_blind_and_balanced(self):
        packet = self.tmp / "packet"
        key = spot.pick(self.skill, self.runs, packet, 4, seed=1)
        sides = [k["run"].split("/")[1] for k in key]
        self.assertEqual(sorted(sides), ["with_skill", "with_skill", "without_skill", "without_skill"])
        self.assertFalse((packet / "spot_check.json").exists())
        text = "\n".join(p.read_text() for p in (packet / "runs").rglob("*") if p.is_file())
        for leak in ("with_skill", "without_skill", '"rec"', "passed", "eval-under-test", str(self.tmp)):
            self.assertNotIn(leak, text, f"{leak!r} leaks into the packet")
        self.assertIn("made.txt (new)", (packet / "runs/s1/changes.md").read_text())
        tools = (packet / "runs/s1/tools.md").read_text()
        self.assertIn('"file_path": "made.txt"', tools)
        self.assertIn('"skill": "demo"', tools)
        self.assertTrue((self.tmp / "packet-key.json").is_file(), "the key sits outside the packet")
        with self.assertRaises(ValueError):
            spot.pick(self.skill, self.runs, packet, 4, seed=1)

    def blind(self, packet, flip=0):
        key = json.loads((self.tmp / "packet-key.json").read_text())
        items = []
        for k in key:
            for r in json.loads((self.runs / k["run"] / "grading.json").read_text())["assertion_results"]:
                items.append({"id": k["id"], "assertion": r["text"], "passed": r["passed"], "evidence": "seen"})
        for it in items[:flip]:
            it["passed"] = not it["passed"]
        (packet / "blind.json").write_text(json.dumps(items))
        return packet / "blind.json"

    def test_compare_counts_agreement_and_lists_every_disagreement(self):
        packet = self.tmp / "packet"
        spot.pick(self.skill, self.runs, packet, 4, seed=2)
        res = spot.compare(packet, self.blind(packet), self.runs)
        self.assertEqual((res["assertions"], res["agreed"], res["rate"]), (8, 8, 1.0))
        res = spot.compare(packet, self.blind(packet, flip=1), self.runs)
        self.assertEqual((res["agreed"], len(res["disagreements"])), (7, 1))
        items = json.loads((packet / "blind.json").read_text())[1:]
        (packet / "blind.json").write_text(json.dumps(items))
        with self.assertRaisesRegex(ValueError, "not graded"):
            spot.compare(packet, packet / "blind.json", self.runs)

    def test_unsettled_is_left_out_and_a_hand_grade_stands_in(self):
        packet = self.tmp / "packet"
        key = spot.pick(self.skill, self.runs, packet, 4, seed=2)
        blind = self.blind(packet)
        run = key[0]["run"]
        g = self.runs / run / "grading.json"
        res = json.loads(g.read_text())
        a = res["assertion_results"][0]
        a["passed"], a["evidence"] = False, "UNSETTLED: the judge disagreed with itself"
        g.write_text(json.dumps(res))
        out = spot.compare(packet, blind, self.runs)
        self.assertEqual((out["assertions"], out["agreed"], out["rate"], out["disagreements"]), (7, 7, 1.0, []))
        self.assertEqual([(u["run"], u["blind"]) for u in out["unsettled"]], [(run, True)])
        hand = self.tmp / "hand.json"
        hand.write_text(json.dumps([{"run": run, "assertion": "a0", "passed": True, "evidence": "read it", "by": "t"}]))
        out = spot.compare(packet, blind, self.runs, hand)
        self.assertEqual((out["assertions"], out["agreed"], out["unsettled"]), (8, 8, []))
        hand.write_text(json.dumps([{"run": run, "assertion": "a0", "passed": False, "evidence": "read it", "by": "t"}]))
        out = spot.compare(packet, blind, self.runs, hand)
        self.assertEqual(len(out["disagreements"]), 1)
        self.assertTrue(out["disagreements"][0]["recorded_evidence"].startswith("hand grade"))

    def record(self, *extra):
        out = self.tmp / "bench.json"
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            rec.main(["--skill", str(self.skill), "--runs", str(self.runs), "--out", str(out), "--model", "m",
                      "--trigger-correct", "1", "--trigger-total", "1", "--trigger-method", "x", *extra])
        return json.loads(out.read_text()), err.getvalue()

    def test_recorder_keeps_agreement_and_holds_a_round_below_the_bar(self):
        b, err = self.record()
        self.assertIn("no blind spot check", err)
        self.assertNotIn("spot_check", b)
        packet = self.tmp / "packet"
        spot.pick(self.skill, self.runs, packet, 4, seed=3)
        res = spot.compare(packet, self.blind(packet, flip=1), self.runs)
        (packet / "spot_check.json").write_text(json.dumps(res))
        with self.assertRaises(SystemExit) as e:
            self.record("--spot-check", str(packet / "spot_check.json"))
        self.assertIn("hand-grade each disagreement", str(e.exception))
        d = res["disagreements"][0]
        hand = self.tmp / "hand.json"
        hand.write_text(json.dumps([{"run": d["run"], "assertion": d["assertion"], "passed": d["blind"],
                                     "evidence": "checked the files", "by": "test"}]))
        b, _ = self.record("--spot-check", str(packet / "spot_check.json"), "--hand-grades", str(hand), "--both-sides-read")
        self.assertEqual(b["spot_check"]["agreed"], 7)
        self.assertEqual(b["spot_check"]["disagreements"], 1)


if __name__ == "__main__":
    unittest.main()
