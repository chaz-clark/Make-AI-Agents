import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import check_refs  # noqa: E402


class DeadRefs(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.write("skills/demo/SKILL.md", "Run `scripts/go.py` and read `references/a.md`.\n")
        self.write("skills/demo/scripts/go.py", "")
        self.write("skills/demo/references/a.md", "Back to `../SKILL.md`; see `scripts/go.py` and `AGENTS.md`.\n")
        self.write("AGENTS.md", "# A\n")

    def write(self, rel, text):
        (self.root / rel).parent.mkdir(parents=True, exist_ok=True)
        (self.root / rel).write_text(text)

    def found(self):
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "add", "-A"], cwd=self.root, check=True)
        return check_refs.dead_refs(self.root)

    def test_paths_resolve_from_the_file_the_skill_or_the_root(self):
        self.assertEqual(self.found(), {})

    def test_a_dead_path_is_found_once_per_file(self):
        self.write("README.md", "Use `make_agent.json` and `old/gone.md`, then `old/gone.md` again, and `tools/`.\n")
        self.assertEqual(self.found(), {"README.md": ["make_agent.json", "old/gone.md", "tools/"]})

    def test_records_code_and_placeholders_are_skipped(self):
        bad = "`gone.json`"
        self.write("docs/audits/x.md", bad)
        self.write("source-docs/x.md", bad)
        self.write("knowledge/learned/2026-01-02-lesson.md", bad)
        self.write("PLAN-2026-07-06.md", bad)
        self.write("guide.md", "\n".join([
            "```", bad, "```", "", "    " + bad, "",
            "`skills/<name>/SKILL.md`, `*.json`, `$HOME/x.md`, `~/a.md`, `/etc/x.json`, `https://x.io/a.md`",
            "`origin/main`, `text/markdown`, `@scope/pkg`, `@AGENTS.md`, `github.com/a/b`, `see this.`",
            "## Change log", f"- moved {bad}", "### 2026", f"- {bad}", "## Next", "`AGENTS.md`"]))
        self.assertEqual(self.found(), {})

    def test_suffixes_products_and_headings(self):
        self.write("a.md", "\n".join([
            "`AGENTS.md#skills` and `skills/demo/scripts/go.py:12` exist; `Node.js` is a product.",
            "## Techniques for larger changes", "`gone1.md`", "## Change log", "`gone2.md`"]))
        self.assertEqual(self.found(), {"a.md": ["gone1.md"]})

    def test_fences_close_only_on_a_matching_marker(self):
        self.write("a.md", "\n".join(["````markdown", "```python", "`gone1.md`", "```", "````", "`gone2.md`"]))
        self.assertEqual(self.found(), {"a.md": ["gone2.md"]})

    def test_list_continuations_are_prose(self):
        self.write("a.md", "- item\n\n    continued with `gone.md`\n")
        self.assertEqual(self.found(), {"a.md": ["gone.md"]})

    def test_allowlist_entries_that_match_nothing_are_reported(self):
        self.write("a.md", "`x.json`")
        self.write("scripts/check_refs_allow.txt", "x.json\nold.json\nb.md: y.json\n")
        self.found()
        w = check_refs.warnings(self.root)
        self.assertEqual(len(w), 1)
        self.assertIn("2 entries no longer match", w[0])
        self.assertIn("b.md: y.json", w[0])

    def test_list_items_are_not_code(self):
        self.write("list.md", "Steps:\n\n    - read `gone.md`\n")
        self.assertEqual(self.found(), {"list.md": ["gone.md"]})

    def test_allowlist_anywhere_and_per_file(self):
        self.write("a.md", "`CLAUDE.md` and `dist/` and `x.json`")
        self.write("b.md", "`x.json`")
        self.write("scripts/check_refs_allow.txt", "# examples\nCLAUDE.md\n`dist/`\na.md: x.json\n")
        self.assertEqual(self.found(), {"b.md": ["x.json"]})

    def test_symlinks_are_not_read_twice(self):
        self.write("doc.md", "`gone.md`")
        (self.root / "doc_link.md").symlink_to("doc.md")
        self.assertEqual(list(self.found()), ["doc.md"])

    def test_warnings_summarise(self):
        self.write("doc.md", " ".join(f"`gone{i}.md`" for i in range(6)))
        w = self.found() and check_refs.warnings(self.root, shown=4)
        self.assertIn("6 backticked paths in 1 files", w[0])
        self.assertTrue(w[1].endswith("(+2 more)"))


if __name__ == "__main__":
    unittest.main()
