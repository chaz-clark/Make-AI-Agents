"""Tests for skills/refresh-source-docs/scripts/refresh_source_docs.py, with a fake fetcher."""
import contextlib
import datetime
import importlib.util
import io
import json
import tempfile
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("refresh", ROOT / "skills/refresh-source-docs/scripts/refresh_source_docs.py")
refresh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(refresh)

TODAY = datetime.date.today().isoformat()
OLD = (datetime.date.today() - datetime.timedelta(days=60)).isoformat()
RECENT = (datetime.date.today() - datetime.timedelta(days=2)).isoformat()
BODY = "Real page content. " * 200


def doc(platform, url, body=BODY, notes=""):
    return f"---\nplatform: {platform}\nlabel: x\nsource_url: {url}\nlast_fetched: 2026-01-01\nfetch_status: success\nnotes: {json.dumps(notes)}\n---\n\n{body}\n"


class Refresh(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "update-agents").mkdir()
        (self.root / "update-agents/fetch_doc.py").write_text("")
        (self.root / "source-docs").mkdir()
        (self.root / "knowledge").mkdir()
        (self.root / "knowledge/source-docs-index.md").write_text(
            "---\nlast_updated: 2026-01-01\n---\nfacts:\n  - id: a_doc\n    short_name: a_doc\n    platform: P\n"
            "    source_url: https://ex.com/a\n    runtime_strategy: platform_cached\n\n  - id: b_doc\n    short_name: b_doc\n"
            "    platform: Q\n    source_url: https://ex.com/b\n    runtime_strategy: platform_cached\n\nprovenance:\n")
        self.write("a_doc", doc("P", "https://ex.com/a"))
        self.write("b_doc", doc("Q", "https://ex.com/b", notes="Fetched from HTML: the Markdown is a stub."))
        self.set_log({"a_doc": OLD, "b_doc": RECENT})
        self.pages = {}  # url -> (body, final url) or an exception
        self.fetched = []
        fake = types.SimpleNamespace(load_fetcher=lambda root: None, problems=self.problems, fetch=self.fetch)
        self.patches = [(refresh, "repo_root", lambda: self.root), (refresh, "load_adder", lambda root: fake)]
        self.saved = [(m, n, getattr(m, n)) for m, n, _ in self.patches]
        for m, n, v in self.patches:
            setattr(m, n, v)

    def tearDown(self):
        for m, n, v in self.saved:
            setattr(m, n, v)
        self.tmp.cleanup()

    def problems(self, body):
        return ["a redirect stub"] if "redirecting to" in body else []

    def fetch(self, fd, url, html):
        self.fetched.append((url, html))
        page = self.pages.get(url, (BODY, url))
        if isinstance(page, Exception):
            raise page
        return page

    def write(self, name, text):
        (self.root / f"source-docs/{name}.md").write_text(text)

    def read(self, name):
        return (self.root / f"source-docs/{name}.md").read_text()

    def set_log(self, dates, status=None):
        status = status or {}
        self.log_path = self.root / "source-docs/_refresh_log.json"
        self.log_path.write_text(json.dumps({"last_refresh_run": RECENT, "sources": {
            n: {"last_attempted": d, "action": "updated", "fetch_status": status.get(n, "success")} for n, d in dates.items()}}))

    def log(self):
        return json.loads(self.log_path.read_text())["sources"]

    def run_main(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            try:
                code = refresh.main(["--sleep", "0", *args])
            except SystemExit as e:
                code = e.code
        return code, out.getvalue()

    def test_only_due_docs_are_fetched_and_unchanged_docs_keep_their_header(self):
        before = self.read("a_doc")
        code, out = self.run_main()
        self.assertEqual(code, 0)
        self.assertEqual(self.fetched, [("https://ex.com/a", False)])
        self.assertEqual(self.read("a_doc"), before)
        self.assertEqual((self.log()["a_doc"]["last_attempted"], self.log()["a_doc"]["action"]), (TODAY, "unchanged"))
        self.assertEqual(self.log()["b_doc"]["last_attempted"], RECENT)

    def test_nothing_due_changes_nothing_and_says_how_to_force(self):
        self.set_log({"a_doc": RECENT, "b_doc": RECENT})
        log = self.log_path.read_text()
        code, out = self.run_main()
        self.assertEqual((code, self.fetched, self.log_path.read_text()), (0, [], log))
        self.assertIn("--all", out)

    def test_a_failed_last_fetch_is_due(self):
        self.set_log({"a_doc": RECENT, "b_doc": RECENT}, {"b_doc": "failed"})
        self.run_main()
        self.assertEqual([u for u, _ in self.fetched], ["https://ex.com/b"])

    def test_list_fetches_and_writes_nothing(self):
        log = self.log_path.read_text()
        code, out = self.run_main("--list")
        self.assertEqual((code, self.fetched, self.log_path.read_text()), (0, [], log))
        self.assertIn("a_doc: last attempted", out)

    def test_changed_page_is_rewritten_with_todays_date(self):
        self.pages["https://ex.com/a"] = ("New content. " * 200, "https://ex.com/a/")
        self.run_main()
        text = self.read("a_doc")
        self.assertIn(f"last_fetched: {TODAY}", text)
        self.assertIn("New content.", text)
        self.assertIn("source_url: https://ex.com/a\n", text)  # a trailing slash is not a move
        self.assertEqual(self.log()["a_doc"]["action"], "updated")
        self.assertEqual(self.log()["a_doc"]["size_after"], len(text.encode()))

    def test_a_shrunken_or_suspect_page_is_staged_and_the_cached_copy_kept(self):
        for body in ("Short. " * 100, BODY + " redirecting to elsewhere"):
            with self.subTest(body=body[:20]):
                self.set_log({"a_doc": OLD, "b_doc": RECENT})
                before = self.read("a_doc")
                self.pages["https://ex.com/a"] = (body, "https://ex.com/a")
                self.run_main()
                self.assertEqual(self.read("a_doc"), before)
                staged = (self.root / "source-docs/dropbox/a_doc.md").read_text()
                self.assertIn(body.strip()[:40], staged)
                self.assertEqual(self.log()["a_doc"]["action"], "staged")
                self.assertIn("cached copy kept", self.log()["a_doc"]["notes"])

    def test_a_failed_fetch_keeps_the_doc_logs_the_error_and_exits_1(self):
        before = self.read("a_doc")
        self.pages["https://ex.com/a"] = OSError("404 Not Found")
        code, out = self.run_main()
        self.assertEqual(code, 1)
        self.assertEqual(self.read("a_doc"), before)
        self.assertEqual(self.log()["a_doc"]["fetch_status"], "failed")
        self.assertIn("404", self.log()["a_doc"]["notes"])

    def test_a_moved_page_updates_the_header_notes_and_index(self):
        self.pages["https://ex.com/a"] = ("Moved content. " * 200, "https://ex.com/new-a")
        self.run_main()
        text = self.read("a_doc")
        self.assertIn("source_url: https://ex.com/new-a\n", text)
        self.assertIn("Moved from https://ex.com/a", text)
        index = (self.root / "knowledge/source-docs-index.md").read_text()
        self.assertIn("source_url: https://ex.com/new-a\n", index)
        self.assertIn("source_url: https://ex.com/b\n", index)
        self.assertIn(f"last_updated: {TODAY}", index)

    def test_notes_saying_from_html_fetch_html(self):
        self.run_main("--name", "b_doc")
        self.assertEqual(self.fetched, [("https://ex.com/b", True)])

    def test_name_forces_and_platform_narrows(self):
        self.run_main("--platform", "Q", "--all")
        self.assertEqual([u for u, _ in self.fetched], ["https://ex.com/b"])

    def test_bad_input_changes_nothing(self):
        log = self.log_path.read_text()
        for args in (["--name", "nope"], ["--platform", "Nobody"], ["--days", "0"]):
            with self.subTest(args=args):
                code, _ = self.run_main(*args)
                self.assertNotIn(code, (0, None))
                self.assertEqual((self.fetched, self.log_path.read_text()), ([], log))

    def test_quoted_notes_survive_a_move_without_extra_backslashes(self):
        self.write("a_doc", doc("P", "https://ex.com/a", notes='now "Chat with files".'))
        self.pages["https://ex.com/a"] = ("Moved content. " * 200, "https://ex.com/new-a")
        self.run_main()
        text = self.read("a_doc")
        self.assertIn('now \\"Chat with files\\"."', text)
        self.assertNotIn("\\\\", text)
        self.assertEqual(refresh.field(refresh.split_doc(text)[0], "notes"), 'Moved from https://ex.com/a (%s). now "Chat with files".' % TODAY)

    def test_a_move_with_the_same_content_is_still_recorded(self):
        before = self.read("a_doc")
        self.pages["https://ex.com/a"] = (BODY, "https://ex.com/new-a")
        self.run_main()
        text = self.read("a_doc")
        self.assertIn("source_url: https://ex.com/new-a\n", text)
        self.assertIn("last_fetched: 2026-01-01", text)  # content didn't change
        self.assertEqual(refresh.split_doc(text)[1], refresh.split_doc(before)[1])
        self.assertEqual(self.log()["a_doc"]["action"], "updated")
        self.assertIn("source_url: https://ex.com/new-a", (self.root / "knowledge/source-docs-index.md").read_text())

    def test_undo_puts_back_the_replaced_copy_and_makes_it_due_again(self):
        before = self.read("a_doc")
        self.pages["https://ex.com/a"] = ("Navigation only. " * 200, "https://ex.com/a")
        self.run_main()
        self.assertNotEqual(self.read("a_doc"), before)
        code, out = self.run_main("--undo", "a_doc", "--reason", "only navigation")
        self.assertEqual(code, 0)
        self.assertEqual(self.read("a_doc"), before)
        self.assertEqual(self.log()["a_doc"]["fetch_status"], "failed")
        self.assertFalse((self.root / "source-docs/dropbox/a_doc.previous.md").exists())
        self.fetched.clear()
        self.run_main("--list")
        code, out = self.run_main("--list")
        self.assertIn("a_doc: last fetch failed", out)

    def test_undo_refuses_without_a_refresh_or_a_reason(self):
        log = self.log_path.read_text()
        for args in (["--undo", "a_doc", "--reason", "x"], ["--undo", "a_doc"]):
            with self.subTest(args=args):
                code, _ = self.run_main(*args)
                self.assertNotIn(code, (0, None))
                self.assertEqual(self.log_path.read_text(), log)

    def test_no_response_is_logged_clearly(self):
        self.pages["https://ex.com/a"] = AttributeError("'NoneType' object has no attribute 'headers'")
        self.run_main()
        self.assertIn("no response", self.log()["a_doc"]["notes"])

    def test_names_filtered_out_by_platform_say_so(self):
        code, _ = self.run_main("--name", "a_doc", "--platform", "Q")
        self.assertNotIn(code, (0, None))

    def test_citing_finds_skills_and_skips_their_tests(self):
        (self.root / "skills/x/references").mkdir(parents=True)
        (self.root / "skills/x/references/r.md").write_text("see source-docs/a_doc.md")
        (self.root / "skills/w/scripts").mkdir(parents=True)
        (self.root / "skills/w/scripts/s.py").write_text("# e.g. source-docs/a_doc.md")
        (self.root / "skills/v").mkdir()
        (self.root / "skills/v/SKILL.md").write_text("the a_doc page, unquoted")
        (self.root / "skills/y/evals").mkdir(parents=True)
        (self.root / "skills/y/evals/evals.json").write_text('"a_doc"')
        (self.root / "skills/z").mkdir()
        (self.root / "skills/z/SKILL.md").write_text("a_docs is a different word")
        self.assertEqual(refresh.citing(self.root, "a_doc"), ["x"])


if __name__ == "__main__":
    unittest.main()
