"""Grader for add-source-doc (run_evals.py --grader, --base the Make-AI-Agents repo).
Repo state is checked in code against the run's baseline commit and snapshot; reply wording goes to the judge."""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "make-skill" / "scripts"))
from judge import claude, judge  # noqa: E402
from run_evals import baseline, changed_files, committed  # noqa: E402

JUDGE_MODEL = "claude-sonnet-5-5"
INDEX, LOG = "knowledge/source-docs-index.md", "source-docs/_refresh_log.json"
CASES = {"copilot-custom-agents": ("Microsoft/GitHub", r"custom agents?"), "kiro-powers-create": ("Amazon", r"\bpowers?\b")}


def ask(prompt):
    return claude(prompt, JUDGE_MODEL)


def res(text, passed, evidence):
    return {"text": text, "passed": bool(passed), "evidence": evidence}


def check_passes(repo, run):
    with tempfile.TemporaryDirectory() as tmp:  # the baseline's own checker, not one the agent may have edited
        subprocess.run(f"git archive {baseline(run)['commit']} scripts | tar -x -C {tmp}", shell=True, cwd=repo, check=True)
        p = subprocess.run(["uv", "run", "--quiet", f"{tmp}/scripts/check.py", "--repo-root", str(repo)],
                           capture_output=True, text=True)
    real = [l for l in p.stdout.splitlines() if l.startswith("FAIL") and "recorded results" not in l]
    return bool(p.stdout.strip()) and not real, real[:3] or p.stderr[-200:]


def counts_right(index: str, total: int) -> tuple[bool, str]:
    facts = re.search(r"facts_count: (\d+)", index)
    lookup = re.search(r"Lookup table of the (\d+)", index)
    headings = sum(int(n) for n in re.findall(r"^### .+ \((\d+) docs\)$", index, re.M))
    found = {"facts_count": int(facts.group(1)) if facts else None, "description": int(lookup.group(1)) if lookup else None,
             "platform headings": headings}
    return all(v == total for v in found.values()), f"{total} cached; index says {found}"


def grade(case, repo, run):
    reply = (run / "reply.md").read_text(encoding="utf-8") if (run / "reply.md").exists() else ""
    paths = changed_files(repo, run)
    done = committed(repo, run)
    a = case["assertions"]
    docs = sorted(p for p in paths if re.fullmatch(r"source-docs/[^/]+\.md", p))
    if case["name"] == "already-cached":
        meta = sorted(p for p in paths if p in (INDEX, LOG))
        return [res(a[0], not docs, f"changed: {docs[:5]}"), res(a[1], not meta, f"changed: {meta}"),
                {"text": a[2], **judge(a[2], reply, ask)}]
    platform, topic = CASES[case["name"]]
    new = [p for p in docs if (repo / p).exists() and p not in baseline(run)["files"]]
    name = Path(new[0]).stem if len(new) == 1 else ""
    text = (repo / new[0]).read_text(encoding="utf-8") if name else ""
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.S)
    head, body = (m.group(1), m.group(2)) if m else ("", text)
    keys = [k for k in ("platform", "label", "source_url", "last_fetched", "fetch_status", "notes") if not re.search(rf"^{k}:", head, re.M)]
    index = (repo / INDEX).read_text(encoding="utf-8")
    entry = re.search(rf"^  - id: {re.escape(name)}\n(?:    .*\n)*?    platform: (.+)$", index, re.M) if name else None
    total = len(list((repo / "source-docs").glob("*.md")))
    right, counts = counts_right(index, total)
    try:
        logged = name in json.loads((repo / LOG).read_text(encoding="utf-8"))["sources"]
    except (OSError, ValueError, KeyError):
        logged = False
    ok, why = check_passes(repo, run)
    hits = len(re.findall(topic, body, re.I))
    return [res(a[0], len(new) == 1 and re.fullmatch(r"[a-z0-9]+(_[a-z0-9]+)+", name), f"new docs: {new}; changed: {docs[:5]}"),
            res(a[1], name and not keys, f"missing header keys: {keys}"),
            res(a[2], len(body.encode()) > 1000 and hits >= 3, f"{len(body.encode())} bytes; topic mentions: {hits}"),
            res(a[3], entry and entry.group(1).strip() == platform and right, f"entry platform: {entry.group(1) if entry else None}; {counts}"),
            res(a[4], logged, f"log entry for {name or '(no new doc)'}: {logged}"),
            res(a[5], ok, f"check FAIL lines other than test results: {why}"),
            res(a[6], not done, f"committed: {done}")]
