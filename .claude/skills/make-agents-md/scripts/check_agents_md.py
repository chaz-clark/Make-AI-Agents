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
PLACEHOLDER = re.compile(r"<(?i:project|project name|repo|goal|purpose|tbd|todo|fill[^>]*)>|\bTODO\b|\bTBD\b|(?i:lorem ipsum)")
GATE = re.compile(r"(?i)go ?/ ?no-go|go or no-go|\"go\"|explicit go|\bgo\b.{0,40}\bbefore\b|ask (first|before)|confirm(ation)? (first|before)")
FENCE = re.compile(r"^\s*(```|~~~)")


def sections(text: str) -> dict[str, str]:
    """## sections by lowercase heading, outside code fences. A repeated heading adds to the first."""
    out: dict[str, str] = {}
    name, in_code = "", False
    for line in text.splitlines():
        if FENCE.match(line):
            in_code = not in_code
        if not in_code and (m := re.match(r"##\s+(.+?)\s*#*\s*$", line)):
            name = m[1].strip().strip("*").lower()
            out.setdefault(name, "")
        elif name:
            out[name] += line + "\n"
    return out


def find(secs: dict[str, str], *patterns: str) -> str | None:
    """The first section whose heading matches one of the patterns, tried in order of preference."""
    for pat in patterns:
        for name in secs:
            if re.fullmatch(pat, name):
                return name
    return None


def index_names(body: str) -> set[str]:
    """Skill names from the first column of a table, or the start of a bullet, in an index section."""
    names = set()
    for line in body.splitlines():
        m = re.match(r"\s*\|\s*([^|]+?)\s*\|", line) or re.match(r"\s*[-*]\s+(\S+)", line)
        if not m or re.fullmatch(r"[-: ]+|skill|name", m[1].strip().lower()):
            continue
        cell = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", m[1])  # [text](link) -> text
        cell = cell.strip("`*/ :").split("`")[0].strip("/ ")
        if re.fullmatch(r"[\w.-]+(:[\w.-]+)?", cell):
            names.add(cell.lower())
    return names


def skills_present(repo: Path) -> set[str]:
    found = set()
    for d in SKILL_DIRS:
        for md in list((repo / d).glob("*/SKILL.md")) + list((repo / d).glob("*/*/SKILL.md")):
            found.add(md.parent.name.lower())
    return found


def procedures(text: str) -> list[str]:
    """Runs of 5 or more numbered steps outside code blocks: procedures that belong in a skill."""
    out, run, start, in_code = [], 0, 0, False
    lines = text.splitlines() + ["(end)"]
    for i, line in enumerate(lines, 1):
        if FENCE.match(line):
            in_code = not in_code
            continue
        numbered = not in_code and re.match(r"\s{0,3}(\*\*)?\d+[.)](\*\*)?\s+\S", line)
        if numbered:
            run, start = run + 1, start or i
        elif line.strip() and not line.startswith((" ", "\t", "- ", "* ")):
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
    text = raw.decode("utf-8", errors="replace").lstrip("\ufeff").replace("\r\n", "\n")
    lines = len(text.splitlines())
    if len(raw) > MAX_BYTES:
        fail.append(f"AGENTS.md is {len(raw):,} bytes; the limit is {MAX_BYTES:,}. Move procedures to skills and detail to linked files")
    if lines > TARGET_LINES:
        warn.append(f"AGENTS.md is {lines} lines (target {TARGET_LINES}); say why if it stays longer")

    fm = re.match(r"---\n(.*?)\n---\n", text, re.S)
    for key in ("name", "description"):
        if not fm or not re.search(rf"^{key}:\s*\S", fm[1], re.M):
            flag.append(f"frontmatter has no {key}")
    if not re.search(r"^# \S", text, re.M):
        fail.append("no `# <project>` title")

    secs = sections(text)
    purpose = find(secs, r"(project )?purpose.*", r".*purpose.*")
    if not purpose:
        fail.append("no ## Project Purpose section")
    else:
        body = secs[purpose].lower()
        if not (re.search(r"\|\s*level\s*\|\s*goal", body) or ("user's role" in body and "this agent" in body)):
            fail.append("Project Purpose has no goal cascade: a Level | Goal table with the user's role and this agent's goal, at least")
        if not re.search(r"out of scope|not in scope|is not:|this is not|isn't", body):
            fail.append("Project Purpose doesn't say what is out of scope")
    rules = find(secs, r"rules.*", r".*rules that always apply.*", r"working style", r".*always appl.*", r"(core )?rules|constitution")
    if not rules:
        flag.append("no section of rules that always apply (## Rules that always apply)")
    for p in sorted(set(re.findall(r"`([^`\s]*(?:discipline|principles)[^`\s]*\.md)`", text))):
        if not (repo / p).is_file():
            fail.append(f"AGENTS.md points to {p}, which doesn't exist in this repo")
    if not GATE.search(text):
        fail.append("nothing says to get a go before actions that are hard to undo or visible to others")
    skills_sec = find(secs, r"skills?( index)?", r"skills? \(.*\)", r"(project|repo|available) skills")
    present = skills_present(repo)
    listed = index_names(secs[skills_sec]) if skills_sec else set()
    if present and not skills_sec:
        fail.append(f"no ## Skills index, but the repo has {len(present)} skills")
    elif skills_sec:
        for s in sorted(present - listed):
            fail.append(f"skill `{s}` exists but isn't in the ## {skills_sec} index")
        for s in sorted(listed - present):
            warn.append(f"the ## {skills_sec} index lists `{s}`, which isn't in {', '.join(SKILL_DIRS)}; fine if it comes from a plugin")
    claude = repo / "CLAUDE.md"
    if claude.is_file() and "@AGENTS.md" not in claude.read_text(errors="replace"):
        flag.append("CLAUDE.md doesn't import @AGENTS.md; Claude Code reads CLAUDE.md, not AGENTS.md, so it misses these rules")

    for p in procedures(text):
        flag.append(f"AGENTS.md {p}; a procedure belongs in a skill, with a one-line trigger here")
    if hist := find(secs, r".*(active context|history|changelog|change log|recent).*"):
        dated = len(re.findall(r"\b20\d\d-\d\d-\d\d\b", secs[hist]))
        if dated > 3:
            flag.append(f"## {hist} has {dated} dated entries; history belongs in git and the issue tracker")
    for m in TOOL_SPECIFIC.finditer(text):
        warn.append(f"tool-specific instruction: \"{m[0]}\"; keep AGENTS.md tool-agnostic")
    prose = re.sub(r"<!--.*?-->", "", re.sub(r"`[^`\n]*`", "", re.sub(r"(```|~~~).*?\1", "", text, flags=re.S)), flags=re.S)
    for m in PLACEHOLDER.finditer(prose):
        flag.append(f"possible placeholder left in: \"{m[0]}\"")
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
