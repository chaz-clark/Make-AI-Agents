"""Find file paths in backticks that point at nothing. Used by check.py, which warns on them.

A reference is a backticked token that names a file or folder: it has a `/` or a known file
extension, no spaces, and no placeholder (`<name>`, `*`, `{x}`, `$VAR`, `...`). It resolves if it
exists relative to the file's folder, the enclosing skill folder, or the repo root; a bare file
name resolves if a file of that name exists anywhere in the repo.

Skipped, because they are records of a past state or copies: source-docs/, skill-evals/,
handoffs/, docs/audits/, docs/proposals/, docs/migrations/, the generated skill copies, symlinks, files
with a date (YYYY-MM-DD) in the name, sections headed as a change log or history, and code
blocks. Intentional examples go in scripts/check_refs_allow.txt, one per line, as `token` (any
file) or `file: token`.
"""
from __future__ import annotations

import re
import subprocess
from collections import defaultdict
from pathlib import Path

ALLOW_FILE = "scripts/check_refs_allow.txt"
SKIP_DIRS = ("source-docs/", "skill-evals/", "handoffs/", "docs/audits/", "docs/proposals/", "docs/migrations/",
             ".claude/skills/", ".agents/skills/", ".git/", "node_modules/")
DATED = re.compile(r"\d{4}-\d{2}-\d{2}")
EXTENSIONS = ("md", "json", "py", "yaml", "yml", "toml", "sh", "txt", "jsonl", "js", "ts")
TOKEN = re.compile(r"`([^`\s]+)`")
LOOKS_LIKE_PATH = re.compile(rf"^(?:[\w.@-]+/)+[\w.@-]*/?$|^[\w.@-]+\.(?:{'|'.join(EXTENSIONS)})$")
PLACEHOLDER = re.compile(r"[<>{}*$|]|\.\.\.|^~|^/|^@|://|^[\w-]+(\.[\w-]+)+/")  # placeholders, absolute, npm, domains
HISTORY_HEADING = re.compile(r"^#{1,6}\s+(change ?log|history|changes)\b", re.I)


def live_markdown(root: Path) -> list[Path]:
    try:
        out = subprocess.run(["git", "ls-files", "-z", "--", "*.md"], cwd=root, capture_output=True, text=True, check=True).stdout
        files = [root / p for p in out.split("\0") if p]
    except (OSError, subprocess.CalledProcessError):
        files = list(root.rglob("*.md"))
    keep = []
    for f in files:
        rel = f.relative_to(root).as_posix()
        if f.is_file() and not f.is_symlink() and not rel.startswith(SKIP_DIRS) and not DATED.search(f.name):
            keep.append(f)
    return sorted(keep)


def prose_lines(text: str):
    """(line number, line) outside code blocks and change-log sections."""
    fence, history_level, prev_blank, in_list = None, 0, True, False
    for n, line in enumerate(text.splitlines(), 1):
        stripped = line.lstrip()
        if fence:
            if re.match(rf"{re.escape(fence[0])}{{{len(fence)},}}\s*$", stripped):
                fence = None
            continue
        if m := re.match(r"(`{3,}|~{3,})", stripped):
            fence = m.group(1)
            continue
        is_item = bool(re.match(r"([-*+]|\d+[.)])\s", stripped))
        indented = line.startswith(("    ", "\t"))
        if indented and prev_blank and not is_item and not in_list:
            continue  # indented code block
        if stripped:
            in_list = is_item or (in_list and indented)
        prev_blank = not stripped
        if m := re.match(r"^(#{1,6})\s", line):
            level = len(m.group(1))
            if history_level and level <= history_level:
                history_level = 0
            if HISTORY_HEADING.match(line):
                history_level = level
                continue
        if history_level:
            continue
        yield n, line


def skill_root(f: Path, root: Path) -> Path | None:
    for d in f.parents:
        if d == root or root not in d.parents:
            return None
        if (d / "SKILL.md").is_file():
            return d
    return None


def load_allow(root: Path) -> tuple[set[str], set[tuple[str, str]]]:
    """Entries that may point at nothing: `token` anywhere, or (file, token)."""
    anywhere, per_file = set(), set()
    p = root / ALLOW_FILE
    if p.is_file():
        for raw in p.read_text(encoding="utf-8").splitlines():
            line = raw.split("#", 1)[0].strip()
            if not line:
                continue
            if ": " in line:
                file, token = line.split(": ", 1)
                per_file.add((file.strip(), token.strip().strip("`")))
            else:
                anywhere.add(line.strip("`"))
    return anywhere, per_file


def dead_refs(root: Path, used: set | None = None) -> dict[str, list[str]]:
    """Live file (relative path) -> the references in it that resolve nowhere. Allowlist entries
    that excused something are added to `used`."""
    root = root.resolve()
    files = live_markdown(root)
    try:
        names = {Path(p).name for p in subprocess.run(["git", "ls-files", "-z"], cwd=root, capture_output=True, text=True,
                                                         check=True).stdout.split("\0") if p}
    except (OSError, subprocess.CalledProcessError):
        names = {p.name for p in root.rglob("*") if p.is_file()}
    anywhere, per_file = load_allow(root)
    out: dict[str, list[str]] = defaultdict(list)
    for f in files:
        rel = f.relative_to(root).as_posix()
        bases = [f.parent, root] + ([s] if (s := skill_root(f, root)) else [])
        for _, line in prose_lines(f.read_text(encoding="utf-8", errors="replace")):
            for token in TOKEN.findall(line):
                token = re.sub(r"(#[\w-]*|:\d+(-\d+)?)$", "", token.rstrip(".,:;"))
                if PLACEHOLDER.search(token) or not LOOKS_LIKE_PATH.match(token):
                    continue
                if "/" not in token and re.fullmatch(r"[A-Z][\w]*\.(js|ts)", token):
                    continue  # "Node.js", "Next.js": product names
                first = token.split("/", 1)[0]
                if "/" in token.rstrip("/") and not token.endswith("/") and "." not in token.rsplit("/", 1)[1] \
                        and not any((b / first).exists() for b in bases):
                    continue  # "origin/main", "text/markdown": slash words, not paths here
                if token in anywhere or (rel, token) in per_file:
                    if used is not None:
                        used.add(token if token in anywhere else (rel, token))
                    continue
                if token in out[rel]:
                    continue
                if "/" not in token.rstrip("/"):
                    if token.rstrip("/") in names or any((b / token).exists() for b in bases):
                        continue
                elif any((b / token).exists() for b in bases):
                    continue
                out[rel].append(token)
    return {k: v for k, v in out.items() if v}


def stale_allow(root: Path, used: set) -> list[str]:
    anywhere, per_file = load_allow(root)
    return sorted([t for t in anywhere if t not in used] + [f"{f}: {t}" for f, t in per_file if (f, t) not in used])


def warnings(root: Path, shown: int = 4) -> list[str]:
    used: set = set()
    found = dead_refs(root, used)
    lines = []
    if stale := stale_allow(root, used):
        lines.append(f"{ALLOW_FILE}: {len(stale)} entries no longer match anything; remove them: {', '.join(stale[:shown])}"
                     + (f" (+{len(stale) - shown} more)" if len(stale) > shown else ""))
    total = sum(len(v) for v in found.values())
    if not total:
        return lines
    lines += [f"{total} backticked paths in {len(found)} files point at nothing (fix them, or list intentional examples "
             f"in {ALLOW_FILE}):"]
    for f, refs in sorted(found.items(), key=lambda kv: -len(kv[1])):
        more = f" (+{len(refs) - shown} more)" if len(refs) > shown else ""
        lines.append(f"  {f}: {', '.join(refs[:shown])}{more}")
    return lines
