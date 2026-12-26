"""make-skill's results recorder: refuses incomplete runs, and hashes like check.py."""
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import check  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "record_results", ROOT / "skills" / "make-skill" / "scripts" / "record_results.py")
rec = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rec)


class Setup(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.skill = self.root / "skills" / "demo"
        (self.skill / "evals").mkdir(parents=True)
        (self.skill / "SKILL.md").write_text("x")
        (self.skill / "evals" / "evals.json").write_text(json.dumps({"evals": [{"id": i, "name": f"c{i}", "assertions": ["a0", "a1"]} for i in range(3)]}))
        for i in range(3):
            for config in rec.CONFIGS:
                for n in range(1, 4):
                    self.write(f"c{i}/{config}/run-{n}", [True, config == "with_skill"])
        self.out = self.root / "skill-evals" / "demo" / "benchmark.json"

    def write(self, run, passes, tokens=1000):
        d = self.root / "runs" / run
        d.mkdir(parents=True, exist_ok=True)
        (d / "grading.json").write_text(json.dumps({"assertion_results": [{"text": f"a{i}", "passed": p} for i, p in enumerate(passes)]}))
        (d / "timing.json").write_text(json.dumps({"total_tokens": tokens, "duration_ms": 2000}))

    def record(self, *extra):
        with redirect_stdout(io.StringIO()):
            return rec.main(["--skill", str(self.skill), "--runs", str(self.root / "runs"), "--out", str(self.out), "--model", "m",
                             "--trigger-correct", "9", "--trigger-total", "10", "--trigger-method", "stand-in", *extra])

    def refused(self, text, *extra):
        with self.assertRaises(SystemExit) as e:
            self.record(*extra)
        self.assertIn(text, str(e.exception))
        self.assertFalse(self.out.exists())

class Record(Setup):
    def test_records_summary_that_the_repo_check_accepts(self):
        self.record()
        b = json.loads(self.out.read_text())
        self.assertEqual(b["run_summary"]["delta"]["pass_rate"], 0.5)
        self.assertEqual(b["run_summary"]["without_skill"]["runs_passing_everything"], "0 of 9")
        self.assertEqual(b["skill_sha256"], check.skill_hash(self.skill))

    def test_gap_counts_discriminating_cases_only_and_warns_on_a_weak_one(self):
        ev = self.skill / "evals" / "evals.json"
        cases = json.loads(ev.read_text())["evals"]
        cases[0]["role"], cases[1]["role"], cases[2]["role"] = "discriminating", "discriminating", "regression"
        ev.write_text(json.dumps({"evals": cases}))
        for n in range(1, 4):  # c1 no longer separates the sides; c2 (regression) does but mustn't count
            self.write(f"c1/without_skill/run-{n}", [True, True])
            self.write(f"c2/without_skill/run-{n}", [False, False])
        err = io.StringIO()
        with redirect_stderr(err):
            self.record()
        s = json.loads(self.out.read_text())["run_summary"]
        self.assertEqual(s["by_case"]["c0"], {"role": "discriminating", "with_skill": 1.0, "without_skill": 0.5, "gap": 0.5})
        self.assertEqual(s["by_case"]["c2"]["gap"], 1.0)
        self.assertEqual(s["discriminating_gap"], 0.25)
        self.assertIn("c1: a discriminating case with a gap of +0%", err.getvalue())
        for c in cases:
            c["role"] = "regression"
        ev.write_text(json.dumps({"evals": cases}))
        err = io.StringIO()
        with redirect_stderr(err):
            self.record()
        self.assertIsNone(json.loads(self.out.read_text())["run_summary"]["discriminating_gap"])
        self.assertIn("no discriminating case", err.getvalue())

    def test_refuses_missing_run(self):
        (self.root / "runs/c1/without_skill/run-3/grading.json").unlink()
        self.refused("c1/without_skill/run-3")

    def test_refuses_runs_graded_differently(self):
        self.write("c0/with_skill/run-1", [True])
        self.refused("not the ones in evals.json")

    def test_refuses_too_few_cases(self):
        (self.skill / "evals" / "evals.json").write_text(json.dumps({"evals": [{"id": 1, "name": "c1", "assertions": ["a0", "a1"]}]}))
        self.refused("at least 3 are needed")

    def test_refuses_when_every_run_skips_the_same_assertion(self):
        for d in (self.root / "runs").glob("*/*/run-*"):
            self.write(d.relative_to(self.root / "runs"), [True])
        self.refused("not the ones in evals.json")

    def test_refuses_repeated_case_names(self):
        case = {"id": 1, "name": "c0", "assertions": ["a0", "a1"]}
        (self.skill / "evals" / "evals.json").write_text(json.dumps({"evals": [case] * 3}))
        self.refused("more than once")

    def test_refuses_bad_values(self):
        self.write("c0/with_skill/run-1", ["true", True])
        self.write("c1/with_skill/run-1", [True, True], tokens=-5)
        self.refused("must be true or false")
        self.write("c0/with_skill/run-1", [True, True])
        self.refused("total_tokens must be a number above 0")

    def test_refuses_uneven_run_counts(self):
        self.write("c0/with_skill/run-4", [True, True])
        self.refused("same number of runs")

    def test_missing_test_cases_give_a_clear_message(self):
        (self.skill / "evals" / "evals.json").unlink()
        self.refused("cannot read test cases")


class ReuseTriggers(Setup):
    def reuse(self):
        with redirect_stdout(io.StringIO()):
            return rec.main(["--skill", str(self.skill), "--runs", str(self.root / "runs"), "--out", str(self.out),
                             "--model", "m", "--reuse-triggers"])

    def setUp(self):
        super().setUp()
        (self.skill / "SKILL.md").write_text("---\nname: demo\ndescription: Does a thing. Use when asked.\n---\n\nBody v1\n")
        (self.skill / "evals" / "trigger_queries.json").write_text('[{"query": "q", "should_trigger": true}]')

    def test_reuses_when_description_and_queries_are_unchanged(self):
        self.record()
        first = json.loads(self.out.read_text())["date"]
        (self.skill / "SKILL.md").write_text("---\nname: demo\ndescription: Does a thing. Use when asked.\n---\n\nBody v2\n")
        self.reuse()
        t = json.loads(self.out.read_text())["trigger"]
        self.assertEqual((t["correct"], t["total"], t["reused_from"]), (9, 10, first))
        self.assertIn("reused", t["method"])
        self.reuse()  # reusing again keeps the original date and doesn't repeat the note
        self.assertEqual(json.loads(self.out.read_text())["trigger"]["method"].count("reused"), 1)

    def test_refuses_when_what_triggering_depends_on_changed(self):
        for change in ("description", "queries"):
            with self.subTest(change):
                self.setUp()
                self.record()
                if change == "description":
                    (self.skill / "SKILL.md").write_text("---\nname: demo\ndescription: Does another thing.\n---\n")
                else:
                    (self.skill / "evals" / "trigger_queries.json").write_text('[{"query": "new", "should_trigger": true}]')
                before = self.out.read_text()
                with self.assertRaises(SystemExit) as e:
                    self.reuse()
                self.assertIn("changed since the last trigger run", str(e.exception))
                self.assertEqual(self.out.read_text(), before)

    def test_refuses_old_results_and_mixed_flags(self):
        self.out.parent.mkdir(parents=True)
        self.out.write_text(json.dumps({"date": "2026-01-01", "trigger": {"method": "x", "correct": 1, "total": 1}}))
        with self.assertRaises(SystemExit) as e:
            self.reuse()
        self.assertIn("don't record what their trigger run tested", str(e.exception))
        with self.assertRaises(SystemExit) as e:
            self.record("--reuse-triggers")
        self.assertIn("or --reuse-triggers alone", str(e.exception))


class HandGrades(Setup):
    def hand(self, items, *extra):
        path = self.root / "hand.json"
        path.write_text(json.dumps(items))
        return ("--hand-grades", str(path), *extra)

    def item(self, run="c0/without_skill/run-1", assertion="a1", passed=True, **kw):
        return {"run": run, "assertion": assertion, "passed": passed, "evidence": "read the reply", "by": "tester", **kw}

    def test_override_is_applied_and_kept(self):
        self.record(*self.hand([self.item(), self.item(run="c1/with_skill/run-2", assertion="a0")], "--both-sides-read"))
        b = json.loads(self.out.read_text())
        run = next(r for r in b["runs"] if r["eval"] == "c0" and r["configuration"] == "without_skill" and r["run"] == "run-1")
        self.assertEqual(run["passed"], 2)
        self.assertEqual(run["hand_graded"][0], {"assertion": "a1", "was": False, "now": True, "evidence": "read the reply", "by": "tester"})
        self.assertEqual(b["hand_grades"]["by_side"]["without_skill"], {"graded": 1, "changed": 1})
        self.assertEqual(b["hand_grades"]["by_side"]["with_skill"], {"graded": 1, "changed": 0})
        self.assertEqual(b["run_summary"]["without_skill"]["runs_passing_everything"], "1 of 9")
        self.assertEqual(json.loads((self.root / "runs/c0/without_skill/run-1/grading.json").read_text())["assertion_results"][1]["passed"], False)

    def test_needs_both_sides_read(self):
        self.refused("--both-sides-read", *self.hand([self.item()]))

    def test_unsettled_judge_results_need_a_hand_grade(self):
        d = self.root / "runs/c0/without_skill/run-1"
        (d / "grading.json").write_text(json.dumps({"assertion_results": [
            {"text": "a0", "passed": True}, {"text": "a1", "passed": False, "evidence": "UNSETTLED: the model judge failed"}]}))
        self.refused("hand-grade them")
        self.record(*self.hand([self.item()], "--both-sides-read"))

    def test_refuses_bad_hand_grades(self):
        for items, text in (
            ([self.item(run="c9/with_skill/run-1")], "must be <case>/<side>/run-N"),
            ([self.item(run="c0/sideways/run-1")], "must be <case>/<side>/run-N"),
            ([self.item(assertion="a")], "matches 2 assertions"),
            ([self.item(assertion="zz")], "matches 0 assertions"),
            ([self.item(passed="yes")], "passed must be true or false"),
            ([self.item(evidence="")], "needs run, assertion, evidence and by"),
            ([self.item(), self.item()], "hand-graded twice"),
            ([self.item(run="c0/with_skill/run-7")], "runs that don't exist"),
            ({"run": "x"}, "expected a JSON list"),
        ):
            with self.subTest(text=text):
                self.refused(text, *self.hand(items, "--both-sides-read"))


if __name__ == "__main__":
    unittest.main()
