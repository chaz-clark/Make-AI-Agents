"""The git guard hook blocks what skips the repo's safeguards, and nothing else."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parents[1] / "hooks" / "guard_git.py"


def run(command, cwd=None, raw=None):
    stdin = raw if raw is not None else json.dumps({"tool_name": "Bash", "tool_input": {"command": command}, "cwd": cwd})
    r = subprocess.run([sys.executable, str(HOOK)], input=stdin, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)["hookSpecificOutput"]["permissionDecisionReason"] if r.stdout.strip() else None


class Guard(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = tmp.name
        g = lambda *a: subprocess.run(["git", *a], cwd=self.repo, capture_output=True, check=True)
        g("init", "-q", "-b", "main")
        g("-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q", "--allow-empty", "-m", "x")

    def test_blocks(self):
        for c in ("git push --force origin feat", "git push -f", "git push origin +feat", "git push --force-with-lease",
                  "git push origin main", "git push origin HEAD:main", "git -C . push origin feat:refs/heads/main",
                  "git commit --no-verify -m x", "git commit -nm x", "git push --no-verify origin feat",
                  "git push origin --delete feat", "cd x && git push -f", "gh pr merge 3 --admin --squash",
                  "echo $(git push -f)", "FOO=1 git push --force", "git push origin HEAD", "git push -u origin @",
                  "git -c core.hooksPath=/dev/null commit -m x", "git push origin :feat", "sudo git push -f",
                  "env git push --force", "command git push -f", "bash -c 'git push -f'", "x; git push -f\n"):
            with self.subTest(c):
                self.assertIsNotNone(run(c, self.repo))

    def test_push_on_main_without_a_ref(self):
        self.assertIn("create a branch", run("git push", self.repo))
        subprocess.run(["git", "switch", "-q", "-c", "feat"], cwd=self.repo, check=True)
        self.assertIsNone(run("git push -u origin feat", self.repo))
        self.assertIsNone(run("git push", self.repo))

    def test_allows(self):
        for c in ("git status", "git commit -m 'fix -n handling'", "git push -u origin feat/x", "git log --no-walk",
                  "gh pr merge 3 --squash --delete-branch", "echo git push -f", "git push --tags",
                  "git commit -m \"$(cat <<'EOF'\nBlocks git push --force and --no-verify\nEOF\n)\"",
                  "git commit -F - <<EOF\ngit push -f is blocked\nEOF", "git commit -m 'mentions git push -f'", "git switch main", "grep -n push -r .", ""):
            with self.subTest(c):
                self.assertIsNone(run(c, self.repo))

    def test_bad_input_is_denied(self):
        self.assertIn("could not read", run(None, raw="not json"))


if __name__ == "__main__":
    unittest.main()
