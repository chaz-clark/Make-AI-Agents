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
    text = text.lstrip("\ufeff").replace("\r\n", "\n")
    m = re.match(r"---\n(.*?)\n---\n?(.*)", text, re.S)
    return (m[1], m[2]) if m else ("", text)


def scalar(raw: str) -> str:
    """One YAML scalar on one line: quotes undone, a trailing comment dropped."""
    raw = raw.strip()
    if m := re.match(r"'((?:[^']|'')*)'", raw):
        return m[1].replace("''", "'")
    if m := re.match(r'"((?:[^"\\]|\\.)*)"', raw):
        return re.sub(r'\\(.)', r'\1', m[1])
    return re.sub(r"\s+#.*$", "", raw).strip()


def parse_value(rest: str, below: list[str]):
    """A top-level YAML value from the text after `key:` and the lines below it.
    Returns a str, a list of str, or a dict of str (one level). Enough for frontmatter."""
    rest = re.sub(r"^(\S.*?)\s+#.*$", r"\1", rest.strip()) if not rest.strip().startswith(("'", '"')) else rest.strip()
    body = [l for l in below if l.strip() and not l.lstrip().startswith("#")]
    if rest.startswith("["):
        return [scalar(x) for x in rest.strip("[] ").split(",") if x.strip()]
    if rest.startswith("{"):
        return {k.strip(): scalar(v) for k, _, v in (x.partition(":") for x in rest.strip("{} ").split(",")) if k.strip()}
    if re.fullmatch(r"[|>][-+]?\d*", rest):
        return "\n".join(l.strip() for l in below).strip()
    if rest:
        return " ".join([scalar(rest)] + [l.strip() for l in body])  # plain scalar, maybe folded over lines
    if body and all(re.match(r"\s*-(\s|$)", l) for l in body if re.match(r"\s*-", l)) and re.match(r"\s*-(\s|$)", body[0]):
        return [scalar(re.sub(r"^\s*-\s*", "", l)) for l in body if re.match(r"\s*-(\s|$)", l)]
    if body:
        indent = min(len(l) - len(l.lstrip()) for l in body)
        out = {}
        for l in body:
            if len(l) - len(l.lstrip()) == indent and (m := re.match(r"\s*([\w.-]+):(.*)$", l)):
                out[m[1]] = scalar(m[2]) if m[2].strip() else ""
        return out
    return ""


def top_level(fm: str) -> dict:
    """The frontmatter's top-level keys."""
    out, key, rest, below = {}, None, "", []
    for line in fm.splitlines() + ["__end__: x"]:
        if m := re.match(r"([A-Za-z_][\w-]*):(.*)$", line):
            if key:
                out[key] = parse_value(rest, below)
            key, rest, below = m[1], m[2], []
        elif key and (line.startswith((" ", "\t", "-")) or not line.strip() or line.startswith("#")):
            below.append(line)
    out.pop("__end__", None)
    return out


def field(fm: str, key: str) -> str:
    value = top_level(fm).get(key, "")
    return ", ".join(value) if isinstance(value, list) else value if isinstance(value, str) else ""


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
        try:
            fm, _ = frontmatter(md.read_text(errors="replace"))
        except OSError as e:
            fail.append(f"skill `{name}`: can't read {md} ({e.strerror})")
            continue
        meta = top_level(fm).get("metadata")
        goal = meta.get("goal", "") if isinstance(meta, dict) else ""
        if goal.strip() in ("", "~", "null"):
            flag.append(f"skill `{name}` declares no goal (metadata.goal); say which goal in the cascade it serves, or drop it")

    claude, codex = {}, {}
    for f in sorted((repo / ".claude/agents").rglob("*.md")):  # Claude Code reads subfolders too
        fm, body = frontmatter(f.read_text(errors="replace"))
        name, desc = field(fm, "name"), field(fm, "description")
        if not name or not desc:
            fail.append(f"{f.relative_to(repo)}: needs name and description in its frontmatter")
            continue
        if not body.strip():
            fail.append(f"{f.relative_to(repo)}: has no instructions below the frontmatter")
        if name in claude:
            flag.append(f"two Claude Code subagents are named `{name}` ({claude[name][3].relative_to(repo)}, {f.relative_to(repo)}); only one loads")
        claude[name] = (desc, body, fm, f)
    for f in sorted((repo / ".codex/agents").glob("*.toml")):
        try:
            data = tomllib.loads(f.read_text(errors="replace").lstrip("\ufeff"))
        except tomllib.TOMLDecodeError as e:
            fail.append(f"{f.relative_to(repo)}: not valid TOML ({e})")
            continue
        missing = [k for k in ("name", "description", "developer_instructions") if not isinstance(data.get(k), str) or not data[k].strip()]
        if missing:
            fail.append(f"{f.relative_to(repo)}: needs {', '.join(missing)} as non-empty text")
            continue
        if data["name"] in codex:
            flag.append(f"two Codex agents are named `{data['name']}`; only one loads")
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
            listed = top_level(claude[name][2]).get("skills", [])
            listed = [listed] if isinstance(listed, str) and listed else listed if isinstance(listed, list) else []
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
