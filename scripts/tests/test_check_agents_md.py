"""make-agents-md's checker: the contract's failures, flags and passes."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("cam", ROOT / "skills/make-agents-md/scripts/check_agents_md.py")
cam = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cam)

GOOD = """---
name: demo
description: A demo repo.
---

# Demo

A small CLI.

## Project Purpose

| Level | Goal |
|---|---|
| User's role | Ship tools for analysts |
| This agent | Keep the CLI working |

**Out of scope:** deploying.

## Rules that always apply

- Read `knowledge/behavioral-discipline.md`.
- Go / no-go before anything hard to undo.

## Skills

| Skill | Use it to |
|---|---|
| `release-notes` | write release notes |
"""


class Check(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.repo = Path(t.name)
        (self.repo / "knowledge").mkdir()
        (self.repo / "knowledge/behavioral-discipline.md").write_text("x")
        (self.repo / "skills/release-notes").mkdir(parents=True)
        (self.repo / "skills/release-notes/SKILL.md").write_text("x")

    def run_on(self, text):
        (self.repo / "AGENTS.md").write_text(text)
        return cam.check(self.repo)

    def test_good_file_passes(self):
        self.assertEqual(self.run_on(GOOD), ([], [], []))

    def test_this_repos_agents_md_passes(self):
        fail, flag, _ = cam.check(ROOT)
        self.assertEqual((fail, flag), ([], []))

    def test_missing_skill_and_stale_index(self):
        (self.repo / ".agents/skills/deploy").mkdir(parents=True)
        (self.repo / ".agents/skills/deploy/SKILL.md").write_text("x")
        fail, _, _ = self.run_on(GOOD.replace("`release-notes` | write", "`old-skill` | write"))
        self.assertTrue(any("`deploy` exists" in f for f in fail))
        self.assertTrue(any("`release-notes` exists" in f for f in fail))
        self.assertTrue(any("lists `old-skill`" in w for w in self.run_on(GOOD.replace("`release-notes` | write", "`old-skill` | write"))[2]))

    def test_procedure_is_flagged(self):
        steps = "\n## Releasing\n\n" + "".join(f"{i}. Do step {i}.\n" for i in range(1, 8))
        fail, flag, _ = self.run_on(GOOD + steps)
        self.assertEqual(fail, [])
        self.assertTrue(any("7 numbered steps" in f for f in flag))

    def test_short_lists_and_code_are_not_procedures(self):
        text = GOOD + "\n## Notes\n\n1. a\n2. b\n3. c\n\n```\n" + "".join(f"{i}. x\n" for i in range(1, 9)) + "```\n"
        self.assertEqual(self.run_on(text)[1], [])

    def test_size_goal_cascade_and_gate(self):
        fail, _, warn = self.run_on(GOOD.replace("goal", "aim").replace("Goal", "Aim").replace("User's role", "Team").replace("Go / no-go", "Be careful") + ("x\n" * 250) + "y" * 24_000)
        for want in ("bytes; the limit", "no goal cascade", "a go before"):
            self.assertTrue(any(want in f for f in fail), want)
        self.assertTrue(any("lines (target 200)" in w for w in warn))

    def test_missing_discipline_file_and_placeholders(self):
        (self.repo / "knowledge/behavioral-discipline.md").unlink()
        fail, flag, _ = self.run_on(GOOD.replace("Ship tools for analysts", "<goal>"))
        self.assertTrue(any("doesn't exist" in f for f in fail))
        self.assertTrue(any("placeholder" in f for f in flag))

    def test_history_and_tool_language(self):
        hist = "\n## Active Context\n\n" + "".join(f"- 2026-0{i}-01 shipped thing\n" for i in range(1, 6)) + "When using Claude Code, run /init.\n"
        _, flag, warn = self.run_on(GOOD + hist)
        self.assertTrue(any("5 dated entries" in f for f in flag))
        self.assertTrue(any("tool-specific" in w for w in warn))


    def test_real_world_shapes_do_not_fail_falsely(self):
        (self.repo / "skills/release-notes").rename(self.repo / "skills/Release_Notes")
        text = (GOOD.replace("Go / no-go before anything hard to undo.", 'Ask for a "go" before anything outward-facing.')
                .replace("## Skills", "## Agent skills\n\nSee docs.\n\n## Skills")
                .replace("| `release-notes` |", "| [Release_Notes](skills/Release_Notes/SKILL.md) |")
                .replace("A small CLI.", "A small CLI for a todo list app.\n\n```\n## Rules\n```\n<!-- TODO: trim -->")).replace("\n", "\r\n")
        self.assertEqual(self.run_on("\ufeff" + text)[0], [])

    def test_claude_md_must_import(self):
        (self.repo / "CLAUDE.md").write_text("# old rules\n")
        self.assertTrue(any("@AGENTS.md" in f for f in self.run_on(GOOD)[1]))
        (self.repo / "CLAUDE.md").write_text("@AGENTS.md\n")
        self.assertEqual(self.run_on(GOOD)[1], [])

    def test_line_count(self):
        _, _, warn = self.run_on(GOOD + "x\n" * (200 - len(GOOD.splitlines())))
        self.assertEqual(warn, [])


if __name__ == "__main__":
    unittest.main()
