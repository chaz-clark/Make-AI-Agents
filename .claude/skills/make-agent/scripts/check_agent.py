#!/usr/bin/env python3
"""Check an agent: its AGENTS.md, its skills' goals and its subagents. Standard library only.

  python3 check_agent.py [REPO]        (default: the current folder)

Runs make-agents-md's AGENTS.md checks when that skill sits beside this one, then:
- every skill declares the goal it serves: metadata.goal in its SKILL.md frontmatter, or, for a
  skill embedded unchanged from another repo, a goal in skills/upstream.json;
- every subagent file is valid: .claude/agents/*.md needs name and description,
  .codex/agents/*.toml needs name, description and developer_instructions;
- where a repo has both, each subagent exists in both with the same description
  and instructions; every subagent is named in AGENTS.md; skills a subagent preloads exist.
Prints FAIL, FLAG and WARN lines; exits 1 if anything FAILed. Changes nothing.
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL_DIRS = ("skills", ".claude/skills", ".agents/skills")


def frontmatter(text: str) -> tuple[str, str]:
    m = re.match(r"\ufeff?---\r?\n(.*?)\r?\n---\r?\n?(.*)", text, re.S)
    return (m[1], m[2]) if m else ("", text)


def field(fm: str, key: str) -> str:
    m = re.search(rf"^{key}:[ \t]*(.*)$", fm, re.M)
    if not m:
        return ""
    value = m[1].strip()
    if value in ("|", ">", "|-", ">-", ""):  # block scalar or list: take the indented lines below
        lines = []
        for l in fm[m.end() + 1:].splitlines():
            if l.startswith((" ", "\t")):
                lines.append(l.strip())
            elif l.strip():
                break
        value = " ".join(lines)
    return value.strip().strip("\"'")


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def agents_md_checks(repo: Path):
    for p in (HERE.parent.parent / "make-agents-md/scripts/check_agents_md.py",):
        if p.is_file():
            spec = importlib.util.spec_from_file_location("check_agents_md", p)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return mod.check(repo)
    return [], [], ["make-agents-md isn't installed beside this skill, so AGENTS.md itself wasn't checked"]


def skills(repo: Path) -> dict[str, Path]:
    found: dict[str, Path] = {}
    for d in SKILL_DIRS:  # canonical skills/ first, so it wins over generated copies
        for md in sorted((repo / d).glob("*/SKILL.md")):
            found.setdefault(md.parent.name, md)
    return found


def check(repo: Path) -> tuple[list[str], list[str], list[str]]:
    fail, flag, warn = agents_md_checks(repo)
    agents_md = (repo / "AGENTS.md").read_text(errors="replace") if (repo / "AGENTS.md").is_file() else ""

    present = skills(repo)
    upstream: dict = {}
    if (repo / "skills/upstream.json").is_file():  # embedded skills stay unchanged, so their goals live here
        try:
            upstream = json.loads((repo / "skills/upstream.json").read_text()).get("skills", {})
        except ValueError:
            warn.append("skills/upstream.json isn't valid JSON")
    for name, md in sorted(present.items()):
        if str(upstream.get(name, {}).get("goal", "")).strip():
            continue
        fm, _ = frontmatter(md.read_text(errors="replace"))
        meta = re.search(r"^metadata:\s*\n((?:[ \t]+.*\n?)*)", fm, re.M)
        goal = re.search(r"^[ \t]+goal:[ \t]*(\S.*)$", meta[1], re.M) if meta else None
        if not goal:
            flag.append(f"skill `{name}` declares no goal (metadata.goal); say which goal in the cascade it serves, or drop it")

    claude, codex = {}, {}
    for f in sorted((repo / ".claude/agents").glob("*.md")):
        fm, body = frontmatter(f.read_text(errors="replace"))
        name, desc = field(fm, "name"), field(fm, "description")
        if not name or not desc:
            fail.append(f"{f.relative_to(repo)}: needs name and description in its frontmatter")
            continue
        if not body.strip():
            fail.append(f"{f.relative_to(repo)}: has no instructions below the frontmatter")
        claude[name] = (desc, body, fm, f)
    for f in sorted((repo / ".codex/agents").glob("*.toml")):
        try:
            data = tomllib.loads(f.read_text(errors="replace"))
        except tomllib.TOMLDecodeError as e:
            fail.append(f"{f.relative_to(repo)}: not valid TOML ({e})")
            continue
        missing = [k for k in ("name", "description", "developer_instructions") if not str(data.get(k, "")).strip()]
        if missing:
            fail.append(f"{f.relative_to(repo)}: missing {', '.join(missing)}")
            continue
        codex[data["name"]] = (data["description"], data["developer_instructions"], f)

    both = (repo / ".claude").is_dir() and ((repo / ".codex").is_dir() or (repo / ".agents").is_dir())
    for name in sorted(set(claude) | set(codex)):
        if both and name not in codex:
            flag.append(f"subagent `{name}` has a Claude Code file but no .codex/agents/{name}.toml")
        if both and name not in claude:
            flag.append(f"subagent `{name}` has a Codex file but no .claude/agents/{name}.md")
        if name in claude and name in codex:
            if norm(claude[name][0]) != norm(codex[name][0]):
                flag.append(f"subagent `{name}`: the Claude Code and Codex descriptions differ")
            if norm(claude[name][1]) != norm(codex[name][1]):
                flag.append(f"subagent `{name}`: the Claude Code body and Codex developer_instructions differ")
        if agents_md and not re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", agents_md):
            flag.append(f"subagent `{name}` isn't named in AGENTS.md, so the agent may not know to use it")
        if name in claude:
            fm = claude[name][2]
            listed = re.findall(r"^[ \t]+-[ \t]*([\w.:-]+)", re.search(r"^skills:\s*\n((?:[ \t]+-.*\n?)*)", fm, re.M)[1]) if re.search(r"^skills:\s*\n", fm, re.M) else []
            for s in listed:
                if s.split(":")[-1] not in present:
                    warn.append(f"subagent `{name}` preloads skill `{s}`, which isn't in this repo; fine if a plugin provides it")
    return fail, flag, warn


def main(argv: list[str]) -> int:
    repo = Path(argv[1] if len(argv) > 1 else ".")
    fail, flag, warn = check(repo)
    for kind, items in (("FAIL", fail), ("FLAG", flag), ("WARN", warn)):
        for item in items:
            print(f"{kind}  {item}")
    print("agent check: " + ("FAILED" if fail else "passed" + (" with flags" if flag else "")))
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
