"""make-agent's checker: skill goals and subagent files."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("ca", ROOT / "skills/make-agent/scripts/check_agent.py")
ca = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ca)

AGENTS = """---
name: demo
description: Demo.
---

# Demo

## Project Purpose

| Level | Goal |
|---|---|
| User's role | Ship tools |
| This agent | Keep the CLI working |

**Out of scope:** deploying.

## Rules that always apply

- Ask go / no-go before anything hard to undo.
- Use `diff-reviewer` before a PR.

## Skills

| Skill | Use it to |
|---|---|
| `release-notes` | write release notes |
"""
SKILL = "---\nname: release-notes\ndescription: Notes.\nmetadata:\n  goal: Make releases easy.\n---\n\nBody\n"
CLAUDE = "---\nname: diff-reviewer\ndescription: Use to review a diff.\ntools: Read, Grep\n---\n\nReview the diff. Change nothing.\n"
CODEX = 'name = "diff-reviewer"\ndescription = "Use to review a diff."\ndeveloper_instructions = """\nReview the diff. Change nothing.\n"""\n'


class Check(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.repo = r = Path(t.name)
        (r / "AGENTS.md").write_text(AGENTS)
        (r / "skills/release-notes").mkdir(parents=True)
        (r / "skills/release-notes/SKILL.md").write_text(SKILL)
        (r / ".claude/agents").mkdir(parents=True)
        (r / ".codex/agents").mkdir(parents=True)
        (r / ".claude/agents/diff-reviewer.md").write_text(CLAUDE)
        (r / ".codex/agents/diff-reviewer.toml").write_text(CODEX)

    def test_good_repo_passes(self):
        self.assertEqual(ca.check(self.repo), ([], [], []))

    def test_this_repo_passes(self):
        fail, flag, _ = ca.check(ROOT)
        self.assertEqual((fail, flag), ([], []))

    def test_skill_without_goal_is_flagged(self):
        (self.repo / "skills/release-notes/SKILL.md").write_text(SKILL.replace("metadata:\n  goal: Make releases easy.\n", ""))
        self.assertTrue(any("declares no goal" in f for f in ca.check(self.repo)[1]))

    def test_upstream_goal_counts(self):
        (self.repo / "skills/release-notes/SKILL.md").write_text(SKILL.replace("metadata:\n  goal: Make releases easy.\n", ""))
        (self.repo / "skills/upstream.json").write_text('{"skills": {"release-notes": {"goal": "Make releases easy."}}}')
        self.assertEqual(ca.check(self.repo)[1], [])

    def test_invalid_subagents_fail(self):
        (self.repo / ".claude/agents/diff-reviewer.md").write_text("---\nname: diff-reviewer\n---\n\nx\n")
        (self.repo / ".codex/agents/diff-reviewer.toml").write_text('name = "diff-reviewer"\ndescription = "x"\n')
        (self.repo / ".codex/agents/broken.toml").write_text("name = \n")
        fail = ca.check(self.repo)[0]
        self.assertTrue(any("needs name and description" in f for f in fail))
        self.assertTrue(any("missing developer_instructions" in f for f in fail))
        self.assertTrue(any("not valid TOML" in f for f in fail))

    def test_mismatch_missing_pair_and_unlisted(self):
        (self.repo / ".codex/agents/diff-reviewer.toml").write_text(CODEX.replace("Change nothing.", "Fix what you find."))
        (self.repo / ".claude/agents/explorer.md").write_text(CLAUDE.replace("diff-reviewer", "explorer"))
        flag = ca.check(self.repo)[1]
        self.assertTrue(any("developer_instructions differ" in f for f in flag))
        self.assertTrue(any("no .codex/agents/explorer.toml" in f for f in flag))
        self.assertTrue(any("`explorer` isn't named in AGENTS.md" in f for f in flag))

    def test_block_scalar_description(self):
        (self.repo / ".claude/agents/diff-reviewer.md").write_text(CLAUDE.replace("description: Use to review a diff.", "description: >\n  Use to review\n  a diff."))
        (self.repo / ".codex/agents/diff-reviewer.toml").write_text(CODEX.replace("Use to review a diff.", "Use to review a diff."))
        self.assertEqual(ca.check(self.repo)[0], [])


if __name__ == "__main__":
    unittest.main()
