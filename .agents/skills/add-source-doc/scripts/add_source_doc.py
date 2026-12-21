#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["requests>=2.31", "html2text>=2024.2.26", "beautifulsoup4>=4.12", "lxml>=5.0"]
# ///
"""Add one page to Make-AI-Agents' source-docs cache: the file with its metadata
header, its index entry, and its refresh-log entry, in one step.

Fetches through update-agents/fetch_doc.py, which prefers the site's own Markdown.
Refuses to write a page that looks wrong (too short, a redirect stub, or a
placeholder for a web component), unless told to.

Usage:
  uv run add_source_doc.py --name vscode_agent_skills --platform "Microsoft/GitHub" \\
      --url https://code.visualstudio.com/docs/agent-customization/agent-skills \\
      --keywords "VS Code agent skills, locations, invocation" [--html] [--notes "..."] [--dry-run]
"""
from __future__ import annotations

import argparse
import datetime
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

MIN_BYTES = 1000
NAME_RE = re.compile(r"^[a-z0-9]+(_[a-z0-9]+)+$")
SUSPECT = [
    (re.compile(r"you're being redirected|redirecting to", re.I), "a redirect stub"),
    (re.compile(r"^\s*<[A-Z][A-Za-z]+\s*/>\s*$", re.M), "a placeholder for a web component (retry with --html)"),
]


def repo_root() -> Path:
    out = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True)
    root = Path(out.stdout.strip())
    if not (root / "update-agents" / "fetch_doc.py").is_file():
        sys.exit("error: run this inside a Make-AI-Agents clone")
    return root


def load_fetcher(root: Path):
    spec = importlib.util.spec_from_file_location("fetch_doc", root / "update-agents" / "fetch_doc.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def fetch(fd, url: str, html: bool) -> tuple[str, str]:
    """Return (markdown body without upstream frontmatter, final URL without .md)."""
    if html:
        r = fd.requests.get(url, headers={"User-Agent": fd.USER_AGENT, "Accept": "text/html"}, timeout=30)
        r.raise_for_status()
        body = fd.html_to_md(r.text)
    else:
        body, r = fd.fetch_page(url)
    m = re.match(r"^---\s*\n.*?\n---\s*\n(.*)$", body, re.S)
    body = (m.group(1) if m else body).strip()
    final = re.sub(r"(/index)?\.md(\.txt)?$", "", r.url)
    return body, final


def problems(body: str) -> list[str]:
    found = [f"only {len(body.encode())} bytes (minimum {MIN_BYTES})"] if len(body.encode()) < MIN_BYTES else []
    return found + [why for rx, why in SUSPECT if rx.search(body)]


def update_index(text: str, name: str, platform: str, keywords: str, url: str, total: int, today: str) -> str:
    q = lambda s: json.dumps(s, ensure_ascii=False)  # noqa: E731
    row = (f"  - id: {name}\n    short_name: {name}\n    platform: {platform}\n"
           f"    topic_keywords: {q(keywords)}\n    source_url: {url}\n    runtime_strategy: platform_cached\n")
    end = re.compile(r"^(provenance|metadata):", re.M).search(text, text.index("facts:")).start()
    text = text[:end].rstrip("\n") + "\n\n" + row + "\n" + text[end:]
    line = f"- `{name}`: {keywords}"
    head = re.search(rf"^### {re.escape(platform)} \((\d+) docs\)\n\n", text, re.M)
    if head:
        stop = text.index("\n\n", head.end())
        text = text[:stop] + "\n" + line + text[stop:]
        text = text.replace(head.group(0), f"### {platform} ({int(head.group(1)) + 1} docs)\n\n", 1)
    else:
        t = text.index("Total: **")
        text = text[:t] + f"### {platform} (1 docs)\n\n{line}\n\n" + text[t:]
    # The total is repeated in prose around the rows. Replace it everywhere except in
    # the rows themselves, whose URLs and keywords may hold the same number.
    old = re.search(r"facts_count: (\d+)", text).group(1)
    top, rows = text.index("facts:"), re.compile(r"^(provenance|metadata):", re.M)
    end = rows.search(text, top).start()
    swap = lambda t: re.sub(rf"\b{old}\b", str(total), t)  # noqa: E731
    text = swap(text[:top]) + text[top:end] + swap(text[end:])
    return re.sub(r"last_updated: \S+", f"last_updated: {today}", text, count=1)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", required=True, help="short name, <platform>_<topic>, lowercase with underscores")
    ap.add_argument("--url", required=True)
    ap.add_argument("--platform", required=True, help='as in the index headings, e.g. "Anthropic", "Microsoft/GitHub"')
    ap.add_argument("--keywords", required=True, help="a short comma-separated topic list for the index")
    ap.add_argument("--notes", default="", help="anything a later refresh should know, e.g. a moved page")
    ap.add_argument("--html", action="store_true", help="convert the HTML page instead of using the site's Markdown")
    ap.add_argument("--force", action="store_true", help="write even if the page looks wrong")
    ap.add_argument("--dry-run", action="store_true", help="fetch and report, write nothing")
    a = ap.parse_args(argv)

    if not NAME_RE.match(a.name):
        sys.exit(f"error: --name '{a.name}' must look like platform_topic (lowercase, underscores)")
    root = repo_root()
    target = root / "source-docs" / f"{a.name}.md"
    index_path = root / "knowledge" / "source-docs-index.md"
    log_path = root / "source-docs" / "_refresh_log.json"
    index = index_path.read_text(encoding="utf-8")
    if target.exists() or re.search(rf"^  - id: {re.escape(a.name)}$", index, re.M):
        sys.exit(f"error: {a.name} is already cached; refresh it instead of adding it")

    fd = load_fetcher(root)
    try:
        body, final = fetch(fd, a.url, a.html)
    except fd.requests.RequestException as e:
        sys.exit(f"error: could not fetch {a.url}: {e}")
    issues = problems(body)
    print(f"{a.name}: {len(body.encode()):,} bytes from {final}")
    for p in issues:
        print(f"  looks wrong: {p}")
    if a.dry_run:
        return 1 if issues else 0
    if issues and not a.force:
        sys.exit("error: not written; fix the URL, try --html, or pass --force if the page is really like this")

    today = datetime.date.today().isoformat()
    target.write_text(
        f"---\nplatform: {a.platform}\nlabel: {a.name}\nsource_url: {final}\nlast_fetched: {today}\n"
        f"fetch_status: success\nnotes: {json.dumps(a.notes, ensure_ascii=False)}\n---\n\n{body}\n",
        encoding="utf-8",
    )
    log = json.loads(log_path.read_text(encoding="utf-8"))
    log["sources"][a.name] = {"last_attempted": today, "action": "added", "size_before": 0,
                              "size_after": target.stat().st_size, "fetch_status": "success", "notes": a.notes}
    log["last_refresh_run"] = today
    log_path.write_text(json.dumps(log, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    total = len(list((root / "source-docs").glob("*.md")))
    index_path.write_text(update_index(index, a.name, a.platform, a.keywords, final, total, today), encoding="utf-8")
    refresher = root / "update-agents" / "doc-refresh-agent.md"
    if refresher.is_file():
        t = refresher.read_text(encoding="utf-8")
        t = re.sub(r"sources_count: \d+", f"sources_count: {total}", t)
        refresher.write_text(re.sub(r"\b\d+ cached platform", f"{total} cached platform", t), encoding="utf-8")
    print(f"  wrote source-docs/{a.name}.md, its index entry, its log entry and the doc counts; {total} docs cached")
    return 0


if __name__ == "__main__":
    sys.exit(main())
