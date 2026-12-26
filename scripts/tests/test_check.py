"""Each check in scripts/check.py must fail on the defect it exists to catch.

Run: uv run --with pyyaml python -m unittest discover -s scripts/tests
"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import check  # noqa: E402
import generate_adapters  # noqa: E402

SKILL = """---
name: demo-skill
description: Use when testing the checks.
---

Do the thing.
"""


class Repo:
    """A throwaway repo with one valid skill, its results, index entry and copies."""

    def __init__(self, tmp: Path):
        self.root = tmp
        self.skill = tmp / "skills" / "demo-skill"
        (self.skill / "evals").mkdir(parents=True)
        (self.skill / "SKILL.md").write_text(SKILL)
        cases = [{"id": i, "prompt": f"p{i}", "expected_output": f"e{i}", "role": "discriminating" if i == 0 else "regression"}
                 for i in range(3)]
        (self.skill / "evals" / "evals.json").write_text(json.dumps({"skill_name": "demo-skill", "evals": cases}))
        (tmp / "AGENTS.md").write_text("# Repo\n\n## Skills\n\n| Skill | Use |\n|---|---|\n| `demo-skill` | testing |\n")
        self.record_results()
        self.sync()

    def record_results(self):
        d = self.root / check.RESULTS_DIR / "demo-skill"
        d.mkdir(parents=True, exist_ok=True)
        (d / "benchmark.json").write_text(json.dumps({
            "skill_sha256": check.skill_hash(self.skill),
            "run_summary": {"with_skill": {}, "without_skill": {}},
            "trigger": {},
        }))

    def sync(self):
        generate_adapters.run(self.root, check=False)

    def errors(self) -> list[str]:
        return check.run(self.root)[0]

    def edit_skill(self, text: str):
        (self.skill / "SKILL.md").write_text(text)
        self.record_results()
        self.sync()


class CheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Repo(Path(self.tmp.name))

    def tearDown(self):
        self.tmp.cleanup()

    def assertFailsWith(self, fragment: str):
        errs = self.repo.errors()
        self.assertTrue(any(fragment in e for e in errs), f"expected '{fragment}' in {errs}")

    def test_valid_repo_passes(self):
        self.assertEqual(self.repo.errors(), [])

    def test_every_case_needs_a_role_and_one_must_discriminate(self):
        ev = self.repo.skill / "evals" / "evals.json"
        data = json.loads(ev.read_text())
        del data["evals"][1]["role"]
        ev.write_text(json.dumps(data))
        self.assertFailsWith('need a "role"')
        data["evals"][1]["role"] = "regression"
        data["evals"][0]["role"] = "regression"
        ev.write_text(json.dumps(data))
        self.assertFailsWith("no discriminating case")

    def test_name_must_match_folder(self):
        self.repo.edit_skill(SKILL.replace("name: demo-skill", "name: other-skill"))
        self.assertFailsWith("must match its folder")

    def test_name_rules(self):
        self.repo.edit_skill(SKILL.replace("name: demo-skill", "name: Demo_Skill"))
        self.assertFailsWith("lowercase")

    def test_non_portable_field_fails(self):
        self.repo.edit_skill(SKILL.replace("description:", "context: fork\ndescription:"))
        self.assertFailsWith("non-portable fields")

    def test_non_portable_field_allowed_when_compatibility_says_claude_code(self):
        self.repo.edit_skill(SKILL.replace("description:", "context: fork\ncompatibility: Needs Claude Code.\ndescription:"))
        self.assertEqual(self.repo.errors(), [])

    def test_body_over_500_lines_fails(self):
        self.repo.edit_skill(SKILL + "line\n" * 500)
        self.assertFailsWith("max 500")

    def test_fewer_than_three_evals_fails(self):
        f = self.repo.skill / "evals" / "evals.json"
        data = json.loads(f.read_text())
        data["evals"] = data["evals"][:2]
        f.write_text(json.dumps(data))
        self.repo.sync()
        self.assertFailsWith("at least 3 test cases")

    def test_results_older_than_skill_fail(self):
        (self.repo.skill / "SKILL.md").write_text(SKILL + "More.\n")
        self.repo.sync()
        self.assertFailsWith("older version of the skill")

    def pend(self, text="Step 7 changed; tests later under #65.\n"):
        f = self.repo.root / check.RESULTS_DIR / "demo-skill" / check.PENDING
        f.write_text(text)
        return f

    def test_pending_tests_warn_instead_of_failing_until_a_release(self):
        (self.repo.skill / "SKILL.md").write_text(SKILL + "More.\n")
        self.repo.sync()
        self.pend()
        errs, warns = check.run(self.repo.root)
        self.assertEqual(errs, [])
        self.assertTrue(any("tests pending (#65)" in w for w in warns), warns)
        errs, _ = check.run(self.repo.root, release=True)
        self.assertTrue(any("a release needs every skill tested" in e for e in errs), errs)

    def test_pending_file_must_name_a_ticket_and_go_once_tested(self):
        (self.repo.skill / "SKILL.md").write_text(SKILL + "More.\n")
        self.repo.sync()
        self.pend("tests later\n")
        self.assertFailsWith("name the ticket")
        self.assertFailsWith("older version of the skill")
        self.pend()
        self.repo.record_results()
        errs, warns = check.run(self.repo.root)
        self.assertEqual(errs, [])
        self.assertTrue(any("results are current; delete it" in w for w in warns), warns)

    def test_pending_does_not_excuse_a_skill_never_tested(self):
        self.pend()
        (self.repo.root / check.RESULTS_DIR / "demo-skill" / "benchmark.json").unlink()
        self.assertFailsWith("no recorded results")

    def test_missing_results_fail(self):
        (self.repo.root / check.RESULTS_DIR / "demo-skill" / "benchmark.json").unlink()
        self.assertFailsWith("no recorded results")

    def test_skill_missing_from_index_fails(self):
        (self.repo.root / "AGENTS.md").write_text("# Repo\n\n## Skills\n\nnone yet\n")
        self.assertFailsWith("not in the ## Skills index")

    def test_index_row_without_skill_fails(self):
        f = self.repo.root / "AGENTS.md"
        f.write_text(f.read_text() + "| `ghost-skill` | gone |\n")
        self.assertFailsWith("skills/ghost-skill does not exist")

    def test_stale_copy_fails(self):
        copy = self.repo.root / ".claude" / "skills" / "demo-skill" / "SKILL.md"
        copy.write_text("hand edit")
        self.assertFailsWith(".claude/skills is stale")

    def test_agents_md_over_byte_limit_fails(self):
        f = self.repo.root / "AGENTS.md"
        f.write_text(f.read_text() + "x" * check.AGENTS_MAX_BYTES)
        with mock.patch.dict(check.BYTE_LIMIT_GRACE, clear=True):
            self.assertFailsWith("max 24,000")

    def test_agents_md_over_200_lines_only_warns(self):
        f = self.repo.root / "AGENTS.md"
        f.write_text(f.read_text() + "line\n" * 250)
        errs, warns = check.run(self.repo.root)
        self.assertEqual(errs, [])
        self.assertTrue(any("target 200" in w for w in warns))


if __name__ == "__main__":
    unittest.main()
