#!/usr/bin/env python3
"""PreToolUse hook for Claude Code and Codex: block git commands that skip or undo this repo's safeguards.

Blocks: force pushes, --no-verify on commit or push, pushes to main (main takes changes only by PR),
and admin merges that bypass the PR checks. Everything else gets no decision, so the tool's
normal permission flow applies. Reads the hook's JSON from stdin; standard library only.

It is a guardrail, not a complete block: a determined command (a script file, an alias) can
still get past it. The rules in AGENTS.md apply either way.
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
    while words and (re.fullmatch(r"\w+=.*", words[0]) or words[0] in ("sudo", "env", "command", "exec", "nohup", "time")):
        words = words[1:]  # leading VAR=value and wrappers
    if len(words) >= 3 and words[0] in ("bash", "sh", "zsh") and "-c" in words[:-1]:
        return check_text(words[words.index("-c") + 1], cwd)
    if words[:1] == ["gh"] and words[1:3] == ["pr", "merge"] and "--admin" in words:
        return "an admin merge skips the PR checks; wait for the check to pass instead"
    if words[:1] != ["git"]:
        return None
    rest = words[1:]
    while rest and rest[0].startswith("-"):  # git -C dir, -c key=value
        if rest[0] == "-c" and rest[1:2] and rest[1].lower().startswith("core.hookspath"):
            return "changing core.hooksPath skips the repo check; fix what the check reports instead"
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
    here = branch(cwd)
    refs = [re.sub(r"^(\+?)(HEAD|@)(?=$|:)", lambda m: m[1] + here, r) for r in refs]
    if any(r.startswith(":") for r in refs):
        return "pushing an empty ref deletes a remote branch"
    if any(r.lstrip("+") == PROTECTED or r.lstrip("+").endswith(f":{PROTECTED}") or r.lstrip("+").endswith(f"refs/heads/{PROTECTED}")
           or r.startswith("+") for r in refs):
        return f"{PROTECTED} takes changes only through a pull request; push a branch and open one"
    if not refs and here == PROTECTED and "--tags" not in args:
        return f"you are on {PROTECTED}, which takes changes only through a pull request; create a branch first"
    return None


def check_text(command: str, cwd: str | None) -> str | None:
    """The first problem in a shell command line, or None. Quotes and heredoc bodies are text, not commands."""
    command = re.sub(r"<<-?\s*(['\"]?)(\w+)\1[^\n]*\n.*?\n\s*\2\s*(\n|$)", "\n", command, flags=re.S)
    lex = shlex.shlex(command, posix=True, punctuation_chars=";&|()<>\n")
    lex.whitespace = " \t\r"
    lex.whitespace_split = True
    try:
        tokens = list(lex)
    except ValueError:
        tokens = command.split()
    words: list[str] = []
    for tok in tokens + [";"]:
        if tok and set(tok) <= set(";&|()<>\n"):
            if why := problem(words, cwd):
                return why
            words = []
        else:
            # $( and backticks open a new command inside a word
            for piece in re.split(r"\$\(|`", tok):
                if piece != tok:
                    if why := problem(words, cwd):
                        return why
                    words = []
                if piece:
                    words.append(piece)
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
    if why := check_text(command or "", cwd):
        deny(f"Blocked by this repo's git guard: {why}. If the user explicitly wants this, they can run it themselves.")
    sys.exit(0)


if __name__ == "__main__":
    main()
