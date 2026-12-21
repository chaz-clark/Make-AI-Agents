#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""The repo's one check, run by the git pre-commit hook and by CI.

Fails (exit 1) on:
  - a skill that breaks the Agent Skills specification (agentskills.io/specification):
    name rules, description and compatibility length, frontmatter fields
  - frontmatter beyond the six portable fields, unless `compatibility` says the
    skill needs Claude Code
  - a SKILL.md body over 500 lines
  - a skill without at least 3 test cases in evals/evals.json, or whose recorded
    with/without results are missing or older than the skill's current content
  - AGENTS.md over 24,000 bytes (Antigravity cuts files off there; Codex at 32 KiB)
  - a skill missing from the AGENTS.md "## Skills" index, or an index row with no skill
  - a stale .claude/skills or .agents/skills copy
Warns on AGENTS.md over 200 lines (Anthropic's target for always-loaded files).

Usage: uv run scripts/check.py [--repo-root PATH]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_adapters  # noqa: E402

PORTABLE_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_SKILL_LINES = 500
MIN_EVALS = 3
AGENTS_MAX_BYTES = 24_000
AGENTS_WARN_LINES = 200
RESULTS_DIR = "skill-evals"
# Files allowed over the byte limit for now, with the issue that removes the exception.
BYTE_LIMIT_GRACE = {"AGENTS.md": "#29"}


def split_frontmatter(text: str) -> tuple[dict | None, str]:
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.S)
    if not m:
        return None, text
    data = yaml.safe_load(m.group(1))
    return (data if isinstance(data, dict) else None), m.group(2)


def skill_hash(skill_dir: Path) -> str:
    """Hash of everything in the skill except its own evals, so results go stale on any edit."""
    h = hashlib.sha256()
    for p in sorted(skill_dir.rglob("*")):
        rel = p.relative_to(skill_dir)
        if p.is_file() and rel.parts[0] != "evals" and not {"__pycache__", ".DS_Store"} & set(rel.parts):
            h.update(rel.as_posix().encode() + b"\0" + p.read_bytes() + b"\0")
    return h.hexdigest()


def check_skill(skill_dir: Path, root: Path) -> list[str]:
    name = skill_dir.name
    errs: list[str] = []
    md = skill_dir / "SKILL.md"
    if not md.is_file():
        return [f"skills/{name}: no SKILL.md"]
    try:
        fm, body = split_frontmatter(md.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        return [f"skills/{name}: frontmatter is not valid YAML ({e.__class__.__name__})"]
    if fm is None:
        return [f"skills/{name}: SKILL.md must start with YAML frontmatter"]

    n = fm.get("name")
    if not isinstance(n, str) or not 1 <= len(n) <= 64 or not NAME_RE.match(n):
        errs.append(f"skills/{name}: name must be 1-64 lowercase letters, digits and single hyphens")
    elif n != name:
        errs.append(f"skills/{name}: name '{n}' must match its folder name")
    d = fm.get("description")
    if not isinstance(d, str) or not 1 <= len(d.strip()) <= 1024:
        errs.append(f"skills/{name}: description is required, at most 1024 characters")
    comp = fm.get("compatibility")
    if comp is not None and (not isinstance(comp, str) or len(comp) > 500):
        errs.append(f"skills/{name}: compatibility must be a string of at most 500 characters")
    meta = fm.get("metadata")
    if meta is not None and not (
        isinstance(meta, dict) and all(isinstance(k, str) and isinstance(v, str) for k, v in meta.items())
    ):
        errs.append(f"skills/{name}: metadata must map strings to strings")
    if "allowed-tools" in fm and not isinstance(fm["allowed-tools"], str):
        errs.append(f"skills/{name}: allowed-tools must be a space-separated string")
    extra = sorted(set(fm) - PORTABLE_FIELDS)
    if extra and "claude code" not in str(comp or "").lower():
        errs.append(
            f"skills/{name}: non-portable fields {extra}; move them under metadata, "
            "or state in compatibility that the skill needs Claude Code"
        )
    lines = body.count("\n") + 1
    if lines > MAX_SKILL_LINES:
        errs.append(f"skills/{name}: SKILL.md body is {lines} lines (max {MAX_SKILL_LINES}); move detail to references/")

    errs += check_evals(skill_dir, root)
    return errs


def check_evals(skill_dir: Path, root: Path) -> list[str]:
    name = skill_dir.name
    ev = skill_dir / "evals" / "evals.json"
    if not ev.is_file():
        return [f"skills/{name}: no evals/evals.json (at least {MIN_EVALS} test cases)"]
    try:
        cases = json.loads(ev.read_text(encoding="utf-8")).get("evals", [])
    except (json.JSONDecodeError, AttributeError):
        return [f"skills/{name}: evals/evals.json is not valid JSON with an 'evals' list"]
    good = [c for c in cases if isinstance(c, dict) and c.get("prompt") and c.get("expected_output")]
    if len(good) < MIN_EVALS:
        return [f"skills/{name}: needs at least {MIN_EVALS} test cases with prompt and expected_output"]

    bench = root / RESULTS_DIR / name / "benchmark.json"
    if not bench.is_file():
        return [f"skills/{name}: no recorded results at {RESULTS_DIR}/{name}/benchmark.json"]
    try:
        b = json.loads(bench.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return [f"{RESULTS_DIR}/{name}/benchmark.json is not valid JSON"]
    errs = []
    if b.get("skill_sha256") != skill_hash(skill_dir):
        errs.append(f"skills/{name}: recorded results are for an older version of the skill; rerun its evals")
    summary = b.get("run_summary", {})
    for config in ("with_skill", "without_skill"):
        if config not in summary:
            errs.append(f"{RESULTS_DIR}/{name}/benchmark.json: no {config} results")
    if "trigger" not in b:
        errs.append(f"{RESULTS_DIR}/{name}/benchmark.json: no trigger results")
    return errs


def indexed_skills(agents_text: str) -> set[str] | None:
    """Skill names in the first column of the table under '## Skills', or None if no such section."""
    m = re.search(r"^## Skills\s*$(.*?)(?=^## |\Z)", agents_text, re.M | re.S)
    if not m:
        return None
    return set(re.findall(r"^\|\s*`([a-z0-9-]+)`\s*\|", m.group(1), re.M))


def check_agents_md(root: Path, skills: list[str]) -> tuple[list[str], list[str]]:
    errs, warns = [], []
    f = root / "AGENTS.md"
    if not f.is_file():
        return ["AGENTS.md is missing"], []
    data = f.read_bytes()
    lines = data.count(b"\n")
    if len(data) > AGENTS_MAX_BYTES:
        msg = f"AGENTS.md is {len(data):,} bytes (max {AGENTS_MAX_BYTES:,})"
        if "AGENTS.md" in BYTE_LIMIT_GRACE:
            warns.append(f"{msg}; allowed until {BYTE_LIMIT_GRACE['AGENTS.md']}")
        else:
            errs.append(msg)
    if lines > AGENTS_WARN_LINES:
        warns.append(f"AGENTS.md is {lines} lines (target {AGENTS_WARN_LINES})")
    listed = indexed_skills(data.decode("utf-8", "replace"))
    if skills and listed is None:
        errs.append("AGENTS.md has no '## Skills' section indexing this repo's skills")
    elif listed is not None:
        errs += [f"AGENTS.md: skill '{s}' is not in the ## Skills index" for s in sorted(set(skills) - listed)]
        errs += [f"AGENTS.md: ## Skills lists '{s}', but skills/{s} does not exist" for s in sorted(listed - set(skills))]
    return errs, warns


def run(root: Path) -> tuple[list[str], list[str]]:
    skill_dirs = sorted(p for p in (root / "skills").iterdir() if p.is_dir()) if (root / "skills").is_dir() else []
    errs: list[str] = []
    for d in skill_dirs:
        errs += check_skill(d, root)
    e, warns = check_agents_md(root, [d.name for d in skill_dirs])
    errs += e
    stale = generate_adapters.run(root, check=True)
    errs += [f"{t} is stale; run: uv run scripts/generate_adapters.py" for t in stale]
    return errs, warns


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parent.parent)
    args = ap.parse_args(argv)
    errs, warns = run(args.repo_root)
    for w in warns:
        print(f"WARN  {w}")
    for e in errs:
        print(f"FAIL  {e}")
    print("check: FAILED" if errs else "check: passed")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
