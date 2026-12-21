"""make-skill's results recorder: refuses incomplete runs, and hashes like check.py."""
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import check  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "record_results", ROOT / "skills" / "make-skill" / "scripts" / "record_results.py")
rec = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rec)


class Record(unittest.TestCase):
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

    def record(self):
        with redirect_stdout(io.StringIO()):
            return rec.main(["--skill", str(self.skill), "--runs", str(self.root / "runs"), "--out", str(self.out), "--model", "m",
                             "--trigger-correct", "9", "--trigger-total", "10", "--trigger-method", "stand-in"])

    def refused(self, text):
        with self.assertRaises(SystemExit) as e:
            self.record()
        self.assertIn(text, str(e.exception))
        self.assertFalse(self.out.exists())

    def test_records_summary_that_the_repo_check_accepts(self):
        self.record()
        b = json.loads(self.out.read_text())
        self.assertEqual(b["run_summary"]["delta"]["pass_rate"], 0.5)
        self.assertEqual(b["run_summary"]["without_skill"]["runs_passing_everything"], "0 of 9")
        self.assertEqual(b["skill_sha256"], check.skill_hash(self.skill))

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


if __name__ == "__main__":
    unittest.main()
