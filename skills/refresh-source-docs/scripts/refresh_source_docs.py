#!/usr/bin/env -S uv run --script
# /// script
# dependencies = [
#   "requests>=2.31",
#   "html2text>=2024.2.26",
#   "beautifulsoup4>=4.12",
#   "lxml>=5.0",
# ]
# ///
"""Refresh this repo's cached vendor docs (source-docs/) that are due.

A doc is due when its last refresh attempt (source-docs/_refresh_log.json) is older than
--days, or that attempt failed. Each due doc is refetched from the URL in its header, the
same way add-source-doc fetches (the site's Markdown, or HTML when the doc's notes say it
came "from HTML"), and then:

  unchanged  the content is the same: only the log entry is dated today
  updated    the doc is rewritten with today's last_fetched; a moved URL is followed and noted
  staged     the new copy looks wrong (too short, a redirect stub, a placeholder) or is under
             half the cached size: it goes to source-docs/dropbox/<name>.md, the cached copy
             stays, and the log says so. Merging it is the user's call.
  failed     the fetch failed: the doc stays, the log records the error

Prints a report: what happened to each doc, and for changed or staged docs, the skills
whose files cite them. Never deletes or commits.

Usage:
  uv run skills/refresh-source-docs/scripts/refresh_source_docs.py --list
  uv run skills/refresh-source-docs/scripts/refresh_source_docs.py
  uv run skills/refresh-source-docs/scripts/refresh_source_docs.py --platform xAI --all
  uv run skills/refresh-source-docs/scripts/refresh_source_docs.py --name claude_code_hooks
"""
from __future__ import annotations

import argparse
import datetime
import difflib
import importlib.util
import json
import re
import subprocess
import sys
import time
from pathlib import Path

SHRINK = 0.5  # a new copy under half the cached size is staged, not written


def repo_root() -> Path:
    out = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    root = Path(out.stdout.strip()) if out.returncode == 0 else None
    if not root or not (root / "update-agents" / "fetch_doc.py").is_file() or not (root / "source-docs").is_dir():
        sys.exit("error: run this inside a Make-AI-Agents clone")
    return root


def load_adder(root: Path):
    """add-source-doc's script: its fetch and its checks for a page that looks wrong."""
    for p in (root / "skills/add-source-doc/scripts/add_source_doc.py",
              Path(__file__).resolve().parents[2] / "add-source-doc/scripts/add_source_doc.py"):
        if p.is_file():
            spec = importlib.util.spec_from_file_location("add_source_doc", p)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return mod
    sys.exit("error: needs the add-source-doc skill (skills/add-source-doc/scripts/add_source_doc.py)")


def split_doc(text: str) -> tuple[str, str]:
    """(header lines without the --- fences, body)."""
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.S)
    if not m:
        raise ValueError("no metadata header")
    return m.group(1), m.group(2).strip()


def field(head: str, key: str) -> str:
    m = re.search(rf"^{key}:\s*(.*)$", head, re.M)
    value = m.group(1).strip() if m else ""
    if value.startswith('"'):
        try:
            return json.loads(value)
        except ValueError:
            return value.strip('"')
    return value


def set_field(head: str, key: str, value: str) -> str:
    if re.search(rf"^{key}:", head, re.M):
        return re.sub(rf"^{key}:.*$", lambda _: f"{key}: {value}", head, count=1, flags=re.M)
    return head + f"\n{key}: {value}"


def squash(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def due(log: dict, names: list[str], cutoff: str, force: bool) -> dict[str, str]:
    """name -> why it is due."""
    out = {}
    for n in names:
        e = log.get(n, {})
        if force:
            out[n] = "asked for"
        elif e.get("fetch_status") != "success":
            out[n] = f"last fetch {e.get('fetch_status', 'never logged')}"
        elif e.get("last_attempted", "") < cutoff:
            out[n] = f"last attempted {e.get('last_attempted') or 'never'}"
    return out


def citing(root: Path, name: str) -> list[str]:
    """Skills whose files (tests left out) name the doc."""
    rx = re.compile(rf"source-docs/{re.escape(name)}\b|`{re.escape(name)}`")
    hits = set()
    for p in (root / "skills").glob("*/**/*"):
        if p.is_file() and p.suffix in (".md", ".py", ".json") and not {"evals", "scripts", "__pycache__"} & set(p.parts):
            if rx.search(p.read_text(encoding="utf-8", errors="replace")):
                hits.add(p.relative_to(root / "skills").parts[0])
    return sorted(hits)


def backup(root: Path, name: str, text: str) -> None:
    """The copy a rewrite replaced, for --undo (in the git-ignored dropbox)."""
    b = root / "source-docs" / "dropbox" / f"{name}.previous.md"
    b.parent.mkdir(parents=True, exist_ok=True)
    b.write_text(text, encoding="utf-8")


def undo(root: Path, log: dict, name: str, reason: str, today: str) -> str:
    """Put back the copy this script last replaced and log the refresh as failed, so it is due again."""
    b = root / "source-docs" / "dropbox" / f"{name}.previous.md"
    if not b.is_file() or log.get(name, {}).get("action") != "updated":
        sys.exit(f"error: no refresh of {name} to undo (its last refresh didn't rewrite it)")
    (root / "source-docs" / f"{name}.md").write_text(b.read_text(encoding="utf-8"), encoding="utf-8")
    b.unlink()
    size = (root / "source-docs" / f"{name}.md").stat().st_size
    log[name] = {"last_attempted": today, "action": "failed", "size_before": size, "size_after": size,
                 "fetch_status": "failed", "notes": f"refresh undone: {reason}"[:300]}
    return f"restored source-docs/{name}.md to the copy before the refresh and logged it as failed, so it is due again"


def refresh_one(root: Path, adder, fd, name: str, today: str) -> dict:
    path = root / "source-docs" / f"{name}.md"
    text = path.read_text(encoding="utf-8")
    head, old = split_doc(text)
    url, notes = field(head, "source_url"), field(head, "notes")
    html = bool(re.search(r"\bfrom HTML\b", notes, re.I))
    entry = {"last_attempted": today, "size_before": len(text.encode()), "size_after": len(text.encode())}
    try:
        new, final = adder.fetch(fd, url, html)
    except Exception as e:  # any failed fetch is logged; the cached copy stays
        why = "no response (rate-limited or blocked?)" if "NoneType" in str(e) else str(e)
        return {**entry, "action": "failed", "fetch_status": "failed", "notes": f"fetch failed: {why}"[:300]}
    moved = final.rstrip("/") != url.rstrip("/")
    if squash(new) == squash(old) and not moved:
        return {**entry, "action": "unchanged", "fetch_status": "success", "notes": notes}
    issues = adder.problems(new)
    if len(new.encode()) < SHRINK * len(old.encode()):
        issues.append(f"{len(new.encode()):,} bytes against {len(old.encode()):,} cached (under half)")
    diff = [l for l in difflib.unified_diff(old.splitlines(), new.splitlines(), lineterm="", n=0)
            if l[:1] in "+-" and not l.startswith(("+++", "---"))]
    changed = f"{sum(l.startswith('+') for l in diff)} lines added, {sum(l.startswith('-') for l in diff)} removed"
    if issues:
        staged = root / "source-docs" / "dropbox" / f"{name}.md"
        staged.parent.mkdir(parents=True, exist_ok=True)
        staged.write_text(f"---\nstaged_for: {name}\nsource_url: {final}\nfetched: {today}\n"
                          f"why: {json.dumps('; '.join(issues))}\n---\n\n{new}\n", encoding="utf-8")
        return {**entry, "action": "staged", "fetch_status": "success", "changed": changed,
                "notes": f"staged in source-docs/dropbox/{name}.md, cached copy kept: {'; '.join(issues)}"}
    if moved:
        notes = f"Moved from {url} ({today}). {notes}".strip()
        head = set_field(set_field(head, "source_url", final), "notes", json.dumps(notes, ensure_ascii=False))
    if squash(new) == squash(old):
        changed = "content unchanged"  # only the URL moved: last_fetched records content changes
    else:
        head = set_field(head, "last_fetched", today)
    head = set_field(head, "fetch_status", "success")
    backup(root, name, text)
    path.write_text(f"---\n{head}\n---\n\n{new}\n", encoding="utf-8")
    return {**entry, "action": "updated", "fetch_status": "success", "size_after": path.stat().st_size,
            "changed": changed, "moved_to": final if moved else "", "notes": notes}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--days", type=int, default=30, help="a doc is due when last attempted more than this many days ago (default 30)")
    ap.add_argument("--name", action="append", default=[], help="refresh this doc now, due or not (repeatable)")
    ap.add_argument("--platform", action="append", default=[], help='only docs of this platform, as in the index, e.g. "xAI" (repeatable)')
    ap.add_argument("--all", action="store_true", help="treat every selected doc as due")
    ap.add_argument("--list", action="store_true", help="say what is due and why; fetch and write nothing")
    ap.add_argument("--undo", metavar="DOC", help="put back the copy a refresh just replaced (the new one looked wrong) and log it as failed")
    ap.add_argument("--reason", default="", help="with --undo: what was wrong with the new copy")
    ap.add_argument("--sleep", type=float, default=1.0, help="seconds between fetches (default 1)")
    a = ap.parse_args(argv)
    if a.days < 1:
        sys.exit("error: --days must be at least 1")

    root = repo_root()
    log_path = root / "source-docs" / "_refresh_log.json"
    index_path = root / "knowledge" / "source-docs-index.md"
    log = json.loads(log_path.read_text(encoding="utf-8"))
    if a.undo:
        if not a.reason:
            sys.exit("error: --undo needs --reason")
        print(undo(root, log["sources"], a.undo, a.reason, datetime.date.today().isoformat()))
        log_path.write_text(json.dumps(log, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return 0
    cached = sorted(p.stem for p in (root / "source-docs").glob("*.md"))
    unknown = [n for n in a.name if n not in cached]
    if unknown:
        sys.exit(f"error: not cached: {', '.join(unknown)} (to add a new page, use add-source-doc)")
    names = a.name or cached
    if a.platform:
        heads = {n: split_doc((root / "source-docs" / f"{n}.md").read_text(encoding="utf-8"))[0] for n in names}
        names = [n for n in names if field(heads[n], "platform") in a.platform]
        if not names:
            sys.exit(f"error: no {'named' if a.name else 'cached'} doc has platform {a.platform}; use a platform heading from the index")
    today = datetime.date.today()
    cutoff = (today - datetime.timedelta(days=a.days)).isoformat()
    todo = due(log["sources"], names, cutoff, bool(a.name) or a.all)
    if not todo:
        print(f"Nothing is due: every selected doc was attempted in the last {a.days} days and its last fetch succeeded. "
              "To refresh anyway, pass --all (with --platform to narrow it) or --name <doc>.")
        return 0
    print(f"{len(todo)} of {len(names)} selected docs due:")
    for n, why in todo.items():
        print(f"  {n}: {why}")
    if a.list:
        return 0

    adder = load_adder(root)
    fd = adder.load_fetcher(root)
    results = {}
    for i, n in enumerate(todo):
        if i:
            time.sleep(a.sleep)
        try:
            results[n] = refresh_one(root, adder, fd, n, today.isoformat())
        except (OSError, ValueError) as e:
            results[n] = {"last_attempted": today.isoformat(), "action": "failed", "fetch_status": "failed",
                          "notes": f"could not read the cached doc: {e}"[:300]}
        log["sources"][n] = {k: v for k, v in results[n].items() if k not in ("changed", "moved_to")}
        log["last_refresh_run"] = today.isoformat()
        log_path.write_text(json.dumps(log, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    index = index_path.read_text(encoding="utf-8")
    for n, r in results.items():
        if r.get("moved_to"):
            index = re.sub(rf"(^  - id: {re.escape(n)}\n(?:    .*\n)*?    source_url: ).*$", lambda m: m.group(1) + r["moved_to"],
                           index, count=1, flags=re.M)
    if any(r.get("moved_to") for r in results.values()):
        index_path.write_text(re.sub(r"last_updated: \S+", f"last_updated: {today.isoformat()}", index, count=1), encoding="utf-8")

    print("\nReport:")
    for action in ("updated", "staged", "failed", "unchanged"):
        group = [n for n, r in results.items() if r["action"] == action]
        if not group:
            continue
        print(f"  {action} ({len(group)}):")
        for n in group:
            r = results[n]
            extra = f"; {r['changed']}" if r.get("changed") else ""
            extra += f"; moved to {r['moved_to']}" if r.get("moved_to") else ""
            extra += f"; {r['notes']}" if action in ("staged", "failed") else ""
            cites = f"; cited by skills: {', '.join(citing(root, n)) or 'none'}" if action in ("updated", "staged") else ""
            print(f"    {n}{extra}{cites}")
    return 1 if any(r["action"] == "failed" for r in results.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
