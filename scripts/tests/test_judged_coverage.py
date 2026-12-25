"""check.py finds judge-graded assertions a case doesn't declare under "judged", before any test
runs (#79): each grader runs on an empty run with a stand-in judge, no agent and no model.

Run: uv run --with pyyaml python -m unittest discover -s scripts/tests
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "skills" / "make-skill" / "scripts"))
import judge  # noqa: E402
import run_evals  # noqa: E402

GRADER = f'''import sys
sys.path.insert(0, {str(ROOT / "skills" / "make-skill" / "scripts")!r})
from judge import Judged, settle

def grade(case, repo, run):
    reply = (run / "reply.md").read_text()
    a = case["assertions"]
    return settle([{{"text": a[0], "passed": True, "evidence": "code"}}, Judged(a[1], a[1], reply)],
                  ask=lambda p: (_ for _ in ()).throw(AssertionError("a model was called")))
'''


def skill(tmp: Path, judged: dict, grader: str = GRADER) -> Path:
    d = tmp / "s"
    (d / "evals").mkdir(parents=True)
    (d / "SKILL.md").write_text("---\nname: s\ndescription: d\n---\n")
    case = {"name": "c1", "prompt": "p", "expected_output": "e", "assertions": ["file written", "says why"], "judged": judged}
    (d / "evals" / "evals.json").write_text(json.dumps({"skill_name": "s", "evals": [case]}))
    (d / "evals" / "grade.py").write_text(grader)
    return d


class Coverage(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)

    def test_an_undeclared_judged_assertion_fails_and_a_declared_one_passes(self):
        errs, warns = run_evals.judged_coverage(skill(self.tmp, {}))
        self.assertEqual(len(errs), 1, errs)
        self.assertIn("'c1'", errs[0])
        self.assertIn("says why", errs[0])
        self.assertNotIn("file written", errs[0])
        shutil.rmtree(self.tmp / "s")
        self.assertEqual(run_evals.judged_coverage(skill(self.tmp, {"says why": "wording"})), ([], []))

    def test_a_grader_that_cant_run_on_an_empty_run_is_a_warning(self):
        errs, warns = run_evals.judged_coverage(skill(self.tmp, {}, "def grade(case, repo, run):\n    raise KeyError('x')\n"))
        self.assertEqual(errs, [])
        self.assertEqual(len(warns), 1)
        self.assertIn("couldn't grade an empty run", warns[0])

    def test_the_real_judge_is_restored(self):
        real = (judge.judge_many, judge.claude)
        run_evals.judged_coverage(skill(self.tmp, {}))
        self.assertEqual((judge.judge_many, judge.claude), real)

    def test_a_grader_calling_the_model_directly_is_a_warning_not_a_call(self):
        direct = "import judge\ndef grade(case, repo, run):\n    judge.claude('p')\n"
        errs, warns = run_evals.judged_coverage(skill(self.tmp, {}, direct))
        self.assertEqual(errs, [])
        self.assertIn("called the model directly", warns[0])

    def test_make_agent_without_its_declaration_reports_exactly_that_assertion(self):
        src = ROOT / "skills" / "make-agent"
        d = self.tmp / "make-agent"
        shutil.copytree(src, d)
        ev = json.loads((d / "evals" / "evals.json").read_text())
        text = "The reply says a skill is the right place, not a new agent"
        for c in ev["evals"]:
            c.get("judged", {}).pop(text, None)
        (d / "evals" / "evals.json").write_text(json.dumps(ev))
        errs, _ = run_evals.judged_coverage(d)
        self.assertEqual(len(errs), 1, errs)
        self.assertIn(text, errs[0])
        self.assertIn("skill-not-agent", errs[0])

    def test_check_py_finds_nothing_on_main(self):
        import check
        skills = sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir())
        self.assertEqual(check.check_judged(ROOT, skills), ([], []))

if __name__ == "__main__":
    unittest.main()
