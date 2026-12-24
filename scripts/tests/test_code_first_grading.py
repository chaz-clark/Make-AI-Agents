"""Code grades by default: the runner refuses judge results for assertions a case doesn't declare as
judged, check.py validates the declarations, and each round writes a report a reviewer reads.

Run: uv run --with pyyaml python -m unittest discover -s scripts/tests
"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "skills" / "make-skill" / "scripts"))
import check  # noqa: E402
import run_evals  # noqa: E402

CASE = {"name": "c1", "prompt": "p", "expected_output": "e", "assertions": ["says why", "file written"],
        "judged": {"says why": "whether a reason is given is a judgement about wording"}}


class Undeclared(unittest.TestCase):
    def test_judge_results_count_only_for_declared_assertions(self):
        declared = run_evals.undeclared_judging({"text": "says why", "passed": True, "evidence": "Model judge: 'because'"}, CASE)
        self.assertTrue(declared["passed"])
        sneaked = run_evals.undeclared_judging({"text": "file written", "passed": True, "evidence": "Model judge: 'done'"}, CASE)
        self.assertFalse(sneaked["passed"])
        self.assertTrue(sneaked["evidence"].startswith("UNSETTLED"))
        code = {"text": "file written", "passed": True, "evidence": "changed: ['a.md']"}
        self.assertEqual(run_evals.undeclared_judging(code, CASE), code)


class Declarations(unittest.TestCase):
    def test_judged_must_name_real_assertions_with_reasons(self):
        self.assertEqual(check.judged_problems(CASE), [])
        self.assertIn("not one of its assertions", check.judged_problems({**CASE, "judged": {"nope": "x"}})[0])
        self.assertIn("gives no reason", check.judged_problems({**CASE, "judged": {"says why": " "}})[0])
        self.assertIn("must map", check.judged_problems({**CASE, "judged": ["says why"]})[0])


class Report(unittest.TestCase):
    def test_report_lists_scores_failures_judged_unsettled_and_unloaded(self):
        with tempfile.TemporaryDirectory() as t:
            out = Path(t)
            def run(side, n, results, loaded=True):
                d = out / "runs" / "c1" / side / f"run-{n}"
                d.mkdir(parents=True)
                (d / "meta.json").write_text(json.dumps({"error": "", "skills_loaded": ["demo:demo"] if loaded else []}))
                (d / "grading.json").write_text(json.dumps({"assertion_results": results}))
            run("with_skill", 1, [{"text": "says why", "passed": True, "evidence": "Model judge: 'because'"},
                                  {"text": "file written", "passed": True, "evidence": "changed"}])
            run("with_skill", 2, [{"text": "says why", "passed": False, "evidence": "UNSETTLED: the model judge failed (x); grade by hand"},
                                  {"text": "file written", "passed": False, "evidence": "changed: []"}], loaded=False)
            run("without_skill", 1, [{"text": "says why", "passed": False, "evidence": "Model judge: nothing in the reply bears on it"},
                                     {"text": "file written", "passed": False, "evidence": "changed: []"}])
            text = run_evals.write_report(out, [CASE], "demo").read_text()
        self.assertIn("**with_skill**: 2 graded runs, 1 passing everything, mean pass rate 50.0%", text)
        self.assertIn("**without_skill**: 1 graded runs, 0 passing everything, mean pass rate 0.0%", text)
        self.assertIn("- c1/with_skill/run-2\n", text.split("## With the skill, but it didn't load")[1])
        self.assertIn("UNSETTLED: the model judge failed", text.split("## UNSETTLED")[1].split("## Failures")[0])
        self.assertIn("c1/without_skill/run-1: file written", text.split("## Failures")[1])
        self.assertIn("PASS says why", text.split("## Judged by the model")[1])


if __name__ == "__main__":
    unittest.main()
