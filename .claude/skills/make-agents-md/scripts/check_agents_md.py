#!/usr/bin/env python3
"""Check a repo's AGENTS.md against the skills-first contract. Standard library only.

  python3 check_agents_md.py [REPO]        (default: the current folder)

Prints FAIL lines (must fix), FLAG lines (probably should fix: say why if you keep it) and
WARN lines (worth a look), then exits 1 if anything FAILed. Changes nothing.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

MAX_BYTES = 24_000  # the lowest limit among Claude Code, Codex and Gemini/Antigravity
TARGET_LINES = 200
SKILL_DIRS = ("skills", ".claude/skills", ".agents/skills")
TOOL_SPECIFIC = re.compile(r"(?i)\b(when|if) (you are |you're )?(using|in) (claude code|cursor|codex|copilot|gemini|aider|windsurf)\b")
PLACEHOLDER = re.compile(r"<(project|repo|name|goal|purpose|tbd|todo|fill[^>]*)>|\bTODO\b|\bTBD\b|lorem ipsum", re.I)


def sections(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    name = ""
    for line in text.splitlines():
        if m := re.match(r"##\s+(.+?)\s*$", line):
            name = m[1].strip().lower()
            out[name] = ""
        elif name:
            out[name] += line + "\n"
    return out


def find(secs: dict[str, str], *words: str) -> str | None:
    for name in secs:
        if any(w in name for w in words):
            return name
    return None


def skills_present(repo: Path) -> set[str]:
    found = set()
    for d in SKILL_DIRS:
        for md in (repo / d).glob("*/SKILL.md"):
            found.add(md.parent.name)
    return found


def procedures(text: str) -> list[str]:
    """Runs of 5 or more numbered steps outside code blocks: procedures that belong in a skill."""
    out, run, start, in_code = [], 0, 0, False
    lines = text.splitlines() + ["(end)"]
    for i, line in enumerate(lines, 1):
        if line.lstrip().startswith("```"):
            in_code = not in_code
        numbered = not in_code and re.match(r"\s{0,3}\d+[.)]\s+\S", line)
        if numbered:
            run, start = run + 1, start or i
        elif line.strip() and not line.startswith((" ", "\t")):
            if run >= 5:
                out.append(f"lines {start}-{i - 1}: {run} numbered steps")
            run, start = 0, 0
    return out


def check(repo: Path) -> tuple[list[str], list[str], list[str]]:
    fail, flag, warn = [], [], []
    path = repo / "AGENTS.md"
    if not path.is_file():
        return [f"{path}: no AGENTS.md"], [], []
    raw = path.read_bytes()
    text = raw.decode("utf-8", errors="replace")
    lines = text.count("\n") + 1
    if len(raw) > MAX_BYTES:
        fail.append(f"AGENTS.md is {len(raw):,} bytes; the limit is {MAX_BYTES:,}. Move procedures to skills and detail to linked files")
    if lines > TARGET_LINES:
        warn.append(f"AGENTS.md is {lines} lines (target {TARGET_LINES}); say why if it stays longer")

    fm = re.match(r"---\n(.*?)\n---\n", text, re.S)
    for key in ("name", "description"):
        if not fm or not re.search(rf"^{key}:\s*\S", fm[1], re.M):
            warn.append(f"frontmatter has no {key}")
    if not re.search(r"^# \S", text, re.M):
        fail.append("no `# <project>` title")

    secs = sections(text)
    purpose = find(secs, "purpose")
    if not purpose:
        fail.append("no ## Project Purpose section")
    else:
        body = secs[purpose].lower()
        if "goal" not in body:
            fail.append("Project Purpose has no goal cascade (the user's role and this agent's goal, at least)")
        if not re.search(r"out of scope|not in scope|is not:|this is not|isn't", body):
            fail.append("Project Purpose doesn't say what is out of scope")
    rules = find(secs, "rule", "working style", "always")
    if not rules:
        fail.append("no section of rules that always apply (## Rules that always apply, or ## Working Style)")
    else:
        body = secs[rules]
        for p in re.findall(r"`([^`]*(?:discipline|principles)[^`]*\.md)`", body):
            if not (repo / p).is_file():
                fail.append(f"the rules point to {p}, which doesn't exist in this repo")
        if not re.search(r"(?i)go / no-go|go/no-go|go or no-go|explicit go|ask (first|before)|confirm(ation)? before", body):
            fail.append("the rules don't say to get a go before actions that are hard to undo or visible to others")
    skills_sec = find(secs, "skill")
    present = skills_present(repo)
    listed = set(re.findall(r"^\|\s*`([a-z0-9][a-z0-9-]*)`\s*\|", secs.get(skills_sec, ""), re.M)) if skills_sec else set()
    if present and not skills_sec:
        fail.append(f"no ## Skills index, but the repo has {len(present)} skills")
    for s in sorted(present - listed):
        fail.append(f"skill `{s}` exists but isn't in the ## Skills index")
    for s in sorted(listed - present):
        fail.append(f"the ## Skills index lists `{s}`, but no {'/'.join(SKILL_DIRS)} folder has it")

    for p in procedures(text):
        flag.append(f"AGENTS.md {p}; a procedure belongs in a skill, with a one-line trigger here")
    if hist := find(secs, "active context", "history", "changelog", "recent"):
        dated = len(re.findall(r"\b20\d\d-\d\d-\d\d\b", secs[hist]))
        if dated > 3:
            flag.append(f"## {hist} has {dated} dated entries; history belongs in git and the issue tracker")
    for m in TOOL_SPECIFIC.finditer(text):
        warn.append(f"tool-specific instruction: \"{m[0]}\"; keep AGENTS.md tool-agnostic")
    for m in PLACEHOLDER.finditer(re.sub(r"`[^`\n]*`", "", re.sub(r"```.*?```", "", text, flags=re.S))):
        fail.append(f"placeholder left in: \"{m[0]}\"")
    return fail, flag, warn


def main(argv: list[str]) -> int:
    repo = Path(argv[1] if len(argv) > 1 else ".")
    fail, flag, warn = check(repo)
    for kind, items in (("FAIL", fail), ("FLAG", flag), ("WARN", warn)):
        for item in items:
            print(f"{kind}  {item}")
    print("agents-md check: " + ("FAILED" if fail else "passed" + (" with flags" if flag else "")))
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
