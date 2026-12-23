#!/usr/bin/env python3
"""PreToolUse hook for Claude Code and Codex: block git commands that skip or undo this repo's safeguards.

Blocks: force pushes, --no-verify on commit or push, pushes to main (main takes changes only by PR),
and admin merges that bypass the PR checks. Everything else gets no decision, so the tool's
normal permission flow applies. Reads the hook's JSON from stdin; standard library only.
"""
from __future__ import annotations

import json
import re
import shlex
import subprocess
import sys

PROTECTED = "main"


def deny(reason: str) -> None:
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                             "permissionDecisionReason": reason}}))
    sys.exit(0)


def branch(cwd: str | None) -> str:
    r = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=cwd or None, capture_output=True, text=True)
    return r.stdout.strip()


def problem(words: list[str], cwd: str | None) -> str | None:
    """Why this one simple command must not run, or None."""
    while words and re.fullmatch(r"\w+=.*", words[0]):  # leading VAR=value
        words = words[1:]
    if words[:1] == ["gh"] and words[1:3] == ["pr", "merge"] and "--admin" in words:
        return "an admin merge skips the PR checks; wait for the check to pass instead"
    if words[:1] != ["git"]:
        return None
    rest = words[1:]
    while rest and rest[0].startswith("-"):  # git -C dir, -c key=value
        rest = rest[2:] if rest[0] in ("-C", "-c") else rest[1:]
    if not rest:
        return None
    cmd, args = rest[0], rest[1:]
    if cmd == "commit" and ("--no-verify" in args or any(re.fullmatch(r"-[a-zA-Z]*n[a-zA-Z]*", a) for a in args)):
        return "--no-verify skips the repo check; fix what the check reports instead"
    if cmd != "push":
        return None
    if "--no-verify" in args:
        return "--no-verify skips the repo check; fix what the check reports instead"
    if any(a.startswith(("--force", "--mirror", "--delete")) or re.fullmatch(r"-[a-zA-Z]*[fd][a-zA-Z]*", a) for a in args):
        return "force pushes, mirrors and remote deletes rewrite or remove shared history"
    refs = [a for a in args if not a.startswith("-")][1:]
    if any(r.lstrip("+") == PROTECTED or r.lstrip("+").endswith(f":{PROTECTED}") or r.lstrip("+").endswith(f"refs/heads/{PROTECTED}")
           or r.startswith("+") for r in refs):
        return f"{PROTECTED} takes changes only through a pull request; push a branch and open one"
    if not refs and branch(cwd) == PROTECTED:
        return f"you are on {PROTECTED}, which takes changes only through a pull request; create a branch first"
    return None


def main() -> None:
    try:
        data = json.load(sys.stdin)
        command = data.get("tool_input", {}).get("command", "")
        if isinstance(command, list):
            command = " ".join(command)
        cwd = data.get("cwd")
    except (ValueError, AttributeError):
        deny("the git guard hook could not read its input")
    for part in re.split(r"&&|\|\||;|\||\n|\$\(|`|\(|\)", command or ""):
        try:
            words = shlex.split(part)
        except ValueError:
            words = part.split()
        if why := problem(words, cwd):
            deny(f"Blocked by this repo's git guard: {why}. If the user explicitly wants this, they can run it themselves.")
    sys.exit(0)


if __name__ == "__main__":
    main()
