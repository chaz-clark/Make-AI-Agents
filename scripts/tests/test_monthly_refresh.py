"""Tests for scripts/monthly_refresh.py's run step, with git, claude and notifications faked."""
import contextlib
import importlib.util
import io
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("monthly_refresh", ROOT / "scripts/monthly_refresh.py")
mr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mr)


class Run(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.clone = Path(self.tmp.name) / "repo-refresh"
        self.clone.mkdir()
        (self.clone / ".git").mkdir()
        (self.clone / mr.MARKER).write_text("x")
        self.calls, self.notes = [], []
        self.remote, self.reply, self.code, self.git_fail = mr.REMOTE, "Opened https://github.com/o/r/pull/9", 0, None

    def tearDown(self):
        self.tmp.cleanup()

    def fake(self, cmd, **kw):
        self.calls.append(cmd)
        if cmd[0] == "git":
            if cmd[1:3] == ["remote", "get-url"]:
                return subprocess.CompletedProcess(cmd, 0, self.remote + "\n", "")
            bad = self.git_fail and cmd[1] == self.git_fail
            return subprocess.CompletedProcess(cmd, 1 if bad else 0, "", "boom" if bad else "")
        if cmd[0] == "osascript":
            self.notes.append(cmd[-1])
            return subprocess.CompletedProcess(cmd, 0, "", "")
        return subprocess.CompletedProcess(cmd, self.code, self.reply, "")

    def go(self, *extra):
        with mock.patch.object(mr.subprocess, "run", side_effect=self.fake):
            return mr.main(["run", "--clone", str(self.clone), *extra])

    def claude_cmd(self):
        return next(c for c in self.calls if c[0] == "claude")

    def test_resets_the_clone_then_runs_claude_without_merge_or_bypass(self):
        self.assertEqual(self.go(), 0)
        gits = [c[1] for c in self.calls if c[0] == "git"]
        self.assertEqual(gits[:5], ["remote", "fetch", "switch", "reset", "clean"])
        cmd = " ".join(self.claude_cmd())
        self.assertNotIn("merge", self.claude_cmd()[self.claude_cmd().index("--allowedTools") + 1])
        self.assertNotIn("dangerously", cmd)
        self.assertNotIn("bypass", cmd)
        self.assertEqual(self.notes, [])

    def test_nothing_due_is_a_success(self):
        self.reply = "Nothing is due.\nnothing due"
        self.assertEqual(self.go(), 0)
        self.assertEqual(self.notes, [])

    def test_failures_notify_and_log(self):
        cases = {"not the clone": dict(remote="https://example.com/other.git"), "git": dict(git_fail="fetch"),
                 "exit": dict(code=1), "limit": dict(reply="You've hit your usage limit\nnothing due"),
                 "no link": dict(reply="I refreshed some docs.")}
        for name, change in cases.items():
            with self.subTest(name):
                self.setUp()
                for k, v in change.items():
                    setattr(self, k, v)
                self.assertEqual(self.go(), 1)
                self.assertEqual(len(self.notes), 1)
                log = next(Path(str(self.clone) + "-logs").glob("*.log"))
                self.assertIn("FAILED", log.read_text())

    def test_a_clone_without_the_marker_is_never_reset(self):
        (self.clone / mr.MARKER).unlink()
        self.assertEqual(self.go(), 1)
        self.assertFalse(any(c[0] == "git" and c[1] in ("reset", "clean") for c in self.calls))
        self.assertFalse(any(c[0] == "claude" for c in self.calls))

    def test_a_git_failure_runs_no_agent(self):
        self.git_fail = "reset"
        self.go()
        self.assertFalse(any(c[0] == "claude" for c in self.calls))

    def test_dry_run_starts_no_agent(self):
        self.assertEqual(self.go("--dry-run"), 0)
        self.assertFalse(any(c[0] == "claude" for c in self.calls))


class Install(unittest.TestCase):
    def test_a_volume_launchd_refuses_gets_the_system_wide_commands(self):
        with tempfile.TemporaryDirectory() as tmp:
            clone = Path(tmp).resolve() / "repo-refresh"
            (clone / ".git").mkdir(parents=True)
            (clone / mr.MARKER).write_text("x")
            agents = Path(tmp) / "LaunchAgents"

            def fake(cmd, **kw):
                if cmd[:2] == ["launchctl", "bootstrap"]:
                    return subprocess.CompletedProcess(cmd, 5, "", "Bootstrap failed: 5: Input/output error")
                out = mr.REMOTE + "\n" if cmd[:3] == ["git", "remote", "get-url"] else ""
                return subprocess.CompletedProcess(cmd, 0, out, "")
            out = io.StringIO()
            with mock.patch.object(mr.subprocess, "run", side_effect=fake), mock.patch.object(mr, "PLIST", agents / "job.plist"), \
                    mock.patch.object(mr.shutil, "which", return_value="/usr/bin/true"), contextlib.redirect_stdout(out):
                code = mr.main(["install", "--clone", str(clone)])
            self.assertEqual(code, 1)
            self.assertFalse((agents / "job.plist").exists())
            self.assertIn(f"sudo cp {clone}-logs/{mr.LABEL}.plist {mr.SYSTEM_PLIST}", out.getvalue())
            self.assertTrue((Path(str(clone) + "-logs") / f"{mr.LABEL}.plist").exists())


if __name__ == "__main__":
    unittest.main()
