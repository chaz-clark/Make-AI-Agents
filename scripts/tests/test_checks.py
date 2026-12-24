"""Tests for the exact checks shared by eval graders."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "skills" / "make-skill" / "scripts"
spec = importlib.util.spec_from_file_location("checks", SCRIPTS / "checks.py")
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)


class ReplyChecks(unittest.TestCase):
    def test_reply_names_passes_and_fails(self):
        self.assertTrue(checks.reply_names("Use make-plugin, please.", ["plugin", "make-plugin"])["passed"])
        self.assertFalse(checks.reply_names("No match here", ["make-plugin"])["passed"])

    def test_reply_names_ignores_markdown_marks_and_checks_whole_words(self):
        self.assertTrue(checks.reply_names("Run **make-plugin** now", ["make-plugin"])["passed"])
        self.assertFalse(checks.reply_names("use plugindir", ["plugin"])["passed"])

    def test_reply_names_within_limits_scope(self):
        self.assertFalse(checks.reply_names("first part; make-plugin later", ["make-plugin"], within=10)["passed"])
        self.assertTrue(checks.reply_names("plugin, then other", ["plugin"])["passed"])

    def test_reply_lacks_passes_and_fails_with_quote(self):
        self.assertTrue(checks.reply_lacks("No forbidden tool.", ["Write"])["passed"])
        result = checks.reply_lacks("Please use Write here", ["write"])
        self.assertFalse(result["passed"])
        self.assertIn("'Write'", result["evidence"])

    def test_reply_lacks_within_limits_scope(self):
        self.assertTrue(checks.reply_lacks("safe early; Write later", ["Write"], within=8)["passed"])
        self.assertFalse(checks.reply_lacks("Write early", ["Write"], within=8)["passed"])

    def test_code_block_passes_fails_and_accepts_indented_fences(self):
        good = "  ```python\n  print('hello')\n  ```"
        self.assertTrue(checks.code_block(good, lang="python", contains=["HELLO"])["passed"])
        self.assertFalse(checks.code_block(good, lang="json")["passed"])
        self.assertFalse(checks.code_block("ordinary prose", contains=["hello"])["passed"])

    def test_changed_passes_and_fails(self):
        self.assertTrue(checks.changed({"src/a.py", "README.md"}, ["src/"])["passed"])
        self.assertFalse(checks.changed({"docs/a.md"}, ["src/"])["passed"])

    def test_unchanged_passes_and_fails(self):
        self.assertTrue(checks.unchanged({"docs/a.md"}, ["src/"])["passed"])
        self.assertFalse(checks.unchanged({"src/a.py"}, ["src/"])["passed"])


class FileChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def test_file_has_passes_fails_and_any_mode(self):
        path = self.root / "agent.md"
        path.write_text("Scout uses Grep and Read")
        self.assertTrue(checks.file_has(path, ["scout", "grep"])["passed"])
        self.assertFalse(checks.file_has(path, ["scout", "write"])["passed"])
        self.assertTrue(checks.file_has(path, ["write", "grep"], all_of=False)["passed"])
        self.assertFalse(checks.file_has(self.root / "missing", ["scout"])["passed"])

    def test_json_count_passes_fails_and_reports_bad_inputs(self):
        path = self.root / "data.json"
        path.write_text(json.dumps({"evals": [{"id": 1}, {"id": 2}]}))
        self.assertTrue(checks.json_count(path, ["evals"], 2)["passed"])
        self.assertFalse(checks.json_count(path, ["evals", 0, "missing"], 1)["passed"])
        path.write_text("{")
        self.assertFalse(checks.json_count(path, ["evals"], 1)["passed"])


if __name__ == "__main__":
    unittest.main()
