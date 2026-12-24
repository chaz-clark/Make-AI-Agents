#!/usr/bin/env python3
"""Run refresh-source-docs unattended each month on this Mac (#54). Standard library only.

  install    (run it yourself in Terminal: macOS won't load a background job that an app such as
             Claude Code wrote) make a dedicated clone (default: <this repo>-refresh, next to it) and a launchd job
             that runs it on the 1st of each month at 09:00; a run missed while asleep happens on wake
  run        one unattended refresh in the dedicated clone: reset it to origin/main, have Claude run
             the skill, open a PR without merging. Logs go to <clone>-logs/; a failure posts a
             macOS notification
  uninstall  remove the launchd job (the clone and logs stay; delete them yourself if you want)
  status     show the job, the clone and the latest log

Claude runs with a fixed tool list and no permission bypass; `gh pr merge` is not on it, so the
run can't merge. Nothing due means no PR.
"""
from __future__ import annotations

import argparse
import datetime
import os
import plistlib
import re
import shutil
import subprocess
import sys
from pathlib import Path

LABEL = "com.make-ai-agents.refresh-source-docs"
MARKER = ".git/monthly-refresh-clone"  # written by install; run resets only a clone that has it
PLIST = Path.home() / "Library/LaunchAgents" / f"{LABEL}.plist"
# launchd won't load a job file from a volume mounted with ownership off (e.g. a home folder on an
# external drive): there the job file goes in /Library/LaunchAgents, which needs sudo.
SYSTEM_PLIST = Path("/Library/LaunchAgents") / f"{LABEL}.plist"


def installed() -> Path | None:
    return next((p for p in (SYSTEM_PLIST, PLIST) if p.exists()), None)
REMOTE = "https://github.com/chaz-clark/Make-AI-Agents.git"
TOOLS = ",".join([
    "Read", "Glob", "Grep", "Skill", "Edit", "Write",
    "Bash(uv run *)", "Bash(git status*)", "Bash(git diff*)", "Bash(git log*)", "Bash(git remote -v)",
    "Bash(git switch -c *)", "Bash(git add *)", "Bash(git commit *)", "Bash(git push -u origin *)",
    "Bash(gh pr create *)", "Bash(gh pr view *)",
])
PROMPT = """Run the monthly doc refresh with the refresh-source-docs skill.

This is an unattended run started by launchd (#54); no one will answer questions. Follow the skill,
with these changes for an unattended run:
- If nothing is due, stop: no branch, no PR. Say so in one line.
- Otherwise commit on a new branch named refresh/source-docs-{date}, push it, and open one PR whose
  body is the skill's report (updated, unchanged, staged, failed; the skills citing each changed doc;
  your recommendation for each staged or failed doc). Do not merge it: the user merges.
- Don't --undo anything yourself; if an updated doc looks wrong, say so in the PR body.
End your reply with the PR's URL, or "nothing due"."""


def git(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)


def notify(message: str) -> None:
    subprocess.run(["osascript", "-e", f'display notification {json_str(message)} with title "Doc refresh failed"'],
                   capture_output=True)


def json_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def env_path() -> str:
    dirs = {str(Path(shutil.which(t)).parent) for t in ("claude", "uv", "gh", "git", "python3") if shutil.which(t)}
    return ":".join(sorted(dirs) + ["/usr/bin", "/bin", "/usr/sbin", "/sbin"])


def install(a) -> int:
    clone = Path(a.clone).expanduser().resolve()
    missing = [t for t in ("claude", "uv", "gh", "git") if not shutil.which(t)]
    if missing:
        sys.exit(f"error: not on PATH: {', '.join(missing)}")
    if clone.exists():
        if git(clone, "remote", "get-url", "origin").stdout.strip() != REMOTE:
            sys.exit(f"error: {clone} exists and isn't a clone of {REMOTE}; pick another --clone")
        if not (clone / MARKER).is_file():
            sys.exit(f"error: {clone} is an existing clone that install didn't make; runs reset it, so pick a new --clone path")
    else:
        p = subprocess.run(["git", "clone", "-q", REMOTE, str(clone)], capture_output=True, text=True)
        if p.returncode:
            sys.exit(f"error: clone failed: {p.stderr.strip()}")
    git(clone, "config", "core.hooksPath", ".githooks")
    (clone / MARKER).write_text("This clone is reset to origin/main by scripts/monthly_refresh.py run. Don't work in it.\n")
    PLIST.parent.mkdir(parents=True, exist_ok=True)
    logs = Path(str(clone) + "-logs")
    logs.mkdir(exist_ok=True)
    plist = {
        "Label": LABEL,
        # python3 found on the job's PATH at run time, so a Homebrew upgrade can't break a versioned path
        "ProgramArguments": ["/usr/bin/env", "python3", str(clone / "scripts/monthly_refresh.py"), "run", "--clone", str(clone)],
        "StartCalendarInterval": {"Day": 1, "Hour": 9, "Minute": 0},
        "EnvironmentVariables": {"PATH": env_path(), "HOME": str(Path.home())},
        "StandardOutPath": str(logs / "launchd.log"),
        "StandardErrorPath": str(logs / "launchd.log"),
    }
    subprocess.run(["launchctl", "bootout", f"gui/{os.getuid()}/{LABEL}"], capture_output=True)
    PLIST.write_bytes(plistlib.dumps(plist))
    p = subprocess.run(["launchctl", "bootstrap", f"gui/{os.getuid()}", str(PLIST)], capture_output=True, text=True)
    if p.returncode:
        if "Input/output error" not in p.stderr:
            sys.exit(f"error: launchctl bootstrap failed: {p.stderr.strip()}")
        PLIST.unlink(missing_ok=True)
        staged = logs / f"{LABEL}.plist"
        staged.write_bytes(plistlib.dumps(plist))
        print(f"launchd won't load a job file from {PLIST.parent} (its volume probably has ownership turned off;\n"
              f"check with: diskutil info / and your home volume, line 'Owners'). Install it system-wide instead:\n\n"
              f"  sudo cp {staged} {SYSTEM_PLIST}\n  sudo chown root:wheel {SYSTEM_PLIST}\n"
              f"  launchctl bootstrap gui/{os.getuid()} {SYSTEM_PLIST}\n\n"
              f"It still runs as you. Undo with: {Path(__file__).name} uninstall, then sudo rm {SYSTEM_PLIST}")
        return 1
    print(f"installed: {PLIST}\n  runs {clone} on the 1st of each month at 09:00; logs in {logs}")
    return 0


def run(a) -> int:
    clone = Path(a.clone).expanduser().resolve()
    logs = Path(str(clone) + "-logs")
    logs.mkdir(parents=True, exist_ok=True)
    today = datetime.date.today().isoformat()
    log = logs / f"{today}.log"

    def fail(why: str) -> int:
        with log.open("a") as f:
            f.write(f"\nFAILED: {why}\n")
        notify(f"{why} See {log}")
        return 1

    if git(clone, "remote", "get-url", "origin").stdout.strip() != REMOTE or not (clone / MARKER).is_file():
        return fail(f"{clone} is not the dedicated clone (made by install); nothing was reset")
    for args in (["fetch", "-q", "origin"], ["switch", "-q", "main"], ["reset", "-q", "--hard", "origin/main"],
                 ["clean", "-fdq", "-e", "source-docs/dropbox/"]):
        p = git(clone, *args)
        if p.returncode:
            return fail(f"git {' '.join(args)}: {p.stderr.strip()[:200]}")
    cmd = ["claude", "-p", PROMPT.format(date=today), "--allowedTools", TOOLS, "--max-turns", "80"]
    if a.dry_run:
        print("would run in", clone, ":", " ".join(cmd[:2]), "<prompt>", *cmd[3:])
        return 0
    try:
        p = subprocess.run(cmd, cwd=clone, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=3600)
    except (OSError, subprocess.TimeoutExpired) as e:
        return fail(f"claude didn't finish: {e}")
    log.write_text(f"{today} exit {p.returncode}\n\n{p.stdout}\n{p.stderr}")
    if p.returncode:
        return fail(f"claude exited {p.returncode}")
    last = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ""
    if re.search(r"usage limit|hit your .*limit", p.stdout, re.I):
        return fail("claude hit a usage limit")
    if not re.search(r"github\.com/\S+/pull/\d+|nothing due", last, re.I):
        return fail("the run ended without a PR link or 'nothing due'")
    print(last)
    return 0


def uninstall(a) -> int:
    subprocess.run(["launchctl", "bootout", f"gui/{os.getuid()}/{LABEL}"], capture_output=True)
    PLIST.unlink(missing_ok=True)
    print("unloaded the launchd job; the clone and its logs are left in place")
    if SYSTEM_PLIST.exists():
        print(f"the job file is system-wide; remove it with: sudo rm {SYSTEM_PLIST}")
    return 0


def status(a) -> int:
    loaded = subprocess.run(["launchctl", "print", f"gui/{os.getuid()}/{LABEL}"], capture_output=True).returncode == 0
    where = installed()
    print(f"job: {'loaded' if loaded else 'not loaded'} ({where or 'no job file'})")
    if where:
        clone = Path(plistlib.loads(where.read_bytes())["ProgramArguments"][-1])
        runs = sorted(Path(str(clone) + "-logs").glob("????-??-??.log"))
        print(f"clone: {clone}\nlatest log: {runs[-1] if runs else 'none yet'}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    default = str(Path(__file__).resolve().parents[1]) + "-refresh"
    for name in ("install", "run"):
        s = sub.add_parser(name)
        s.add_argument("--clone", default=default, help=f"the dedicated clone (default {default})")
        if name == "run":
            s.add_argument("--dry-run", action="store_true", help="reset the clone and show the command; run no agent")
    sub.add_parser("uninstall")
    sub.add_parser("status")
    a = ap.parse_args(argv)
    return {"install": install, "run": run, "uninstall": uninstall, "status": status}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
