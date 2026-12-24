"""Test repos for refresh-source-docs (run_evals.py --fixture, --base the Make-AI-Agents repo).
Every log entry and header date is set to yesterday so nothing is due unless a case makes it so,
whichever date an agent goes by."""
import datetime
import json
import re
from pathlib import Path

STALE = ["xai_overview", "xai_grok_build", "xai_imagine"]  # refresh-stale: attempted 60 days ago
OUTDATED = "xai_grok_build"  # refresh-stale: its cached body is cut to a third, so the live page differs
PADDED = "claude_code_plugins"  # suspect-shrink: its cached body is tripled, so the live page is under half


def build(case: str, d: Path) -> None:
    today = datetime.date.today()
    log_path = d / "source-docs/_refresh_log.json"
    log = json.loads(log_path.read_text(encoding="utf-8"))
    for v in log["sources"].values():
        v["last_attempted"] = (today - datetime.timedelta(days=1)).isoformat()
    log["last_refresh_run"] = (today - datetime.timedelta(days=1)).isoformat()
    if case == "refresh-stale":
        for name in STALE:
            log["sources"][name]["last_attempted"] = (today - datetime.timedelta(days=60)).isoformat()
        cut(d / f"source-docs/{OUTDATED}.md", lambda body: body[: len(body) // 3])
    if case == "suspect-shrink":
        cut(d / f"source-docs/{PADDED}.md", lambda body: body + ("\n\n" + body) * 2)
    log_path.write_text(json.dumps(log, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for name, v in log["sources"].items():
        path = d / f"source-docs/{name}.md"
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            path.write_text(re.sub(r"^last_fetched: .*$", f"last_fetched: {v['last_attempted']}", text, count=1, flags=re.M),
                            encoding="utf-8")


def cut(path: Path, change) -> None:
    text = path.read_text(encoding="utf-8")
    head, body = text.split("\n---\n", 1)
    path.write_text(head + "\n---\n" + change(body), encoding="utf-8")
