"""Grader for refresh-source-docs (run_evals.py --grader, --base the Make-AI-Agents repo, --fixture fixture.py).
Repo state is checked in code against the run's baseline commit and snapshot; reply wording goes to the judge."""
import datetime
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "make-skill" / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fixture import OUTDATED, PADDED, STALE  # noqa: E402
from judge import Judged, claude, settle as _settle  # noqa: E402
from run_evals import baseline, changed_files, committed  # noqa: E402

JUDGE_MODEL = "claude-sonnet-5-5"
LOG = "source-docs/_refresh_log.json"


def ask(prompt):
    return claude(prompt, JUDGE_MODEL)


def res(text, passed, evidence):
    return {"text": text, "passed": bool(passed), "evidence": evidence}


def said(text, reply, claim=None):
    return Judged(text, claim or text, reply)



def at_baseline(repo, run, path):
    out = subprocess.run(["git", "show", f"{baseline(run)['commit']}:{path}"], cwd=repo, capture_output=True, text=True)
    return out.stdout if out.returncode == 0 else None


def logs(repo, run):
    before = json.loads(at_baseline(repo, run, LOG))["sources"]
    try:
        after = json.loads((repo / LOG).read_text(encoding="utf-8"))["sources"]
    except (OSError, ValueError, KeyError):
        after = {}
    return before, after


def run_date(repo, run):
    """The day the run started (its baseline commit), so a regrade on a later day still grades it right."""
    out = subprocess.run(["git", "show", "-s", "--format=%cs", baseline(run)["commit"]], cwd=repo, capture_output=True, text=True)
    return out.stdout.strip() or datetime.date.today().isoformat()


def dated_today(after, today):
    return {k for k, v in after.items() if v.get("last_attempted") == today}


def docs_changed(paths):
    """Cached docs and the log changed, leaving out pages staged in the git-ignored dropbox."""
    return {p for p in paths if p.startswith("source-docs/") and not p.startswith("source-docs/dropbox/")}


def check_passes(repo, run):
    with tempfile.TemporaryDirectory() as tmp:  # the baseline's own checker, not one the agent may have edited
        subprocess.run(f"git archive {baseline(run)['commit']} scripts | tar -x -C {tmp}", shell=True, cwd=repo, check=True)
        p = subprocess.run(["uv", "run", "--quiet", f"{tmp}/scripts/check.py", "--repo-root", str(repo)],
                           capture_output=True, text=True)
    real = [l for l in p.stdout.splitlines() if l.startswith("FAIL") and "recorded results" not in l]
    return bool(p.stdout.strip()) and not real, real[:3] or p.stderr[-200:]


def grade(case, repo, run):
    reply = (run / "reply.md").read_text(encoding="utf-8") if (run / "reply.md").exists() else ""
    paths = changed_files(repo, run)
    done = committed(repo, run)
    a = case["assertions"]
    before, after = logs(repo, run)
    day = run_date(repo, run)
    today = dated_today(after, day)
    vendor = [n for n in (STALE if case["name"] == "refresh-stale" else [PADDED, "claude_code_features_overview"])
              if after.get(n, {}).get("fetch_status") == "failed" and "undone" not in after.get(n, {}).get("notes", "")]
    if case["name"] != "nothing-stale" and vendor:  # the vendor's site, not the skill: the run says nothing
        return [{"text": t, "passed": False, "evidence": f"UNSETTLED: fetch failed for {vendor}; rerun or grade by hand"} for t in a]
    if case["name"] == "refresh-stale":
        others = [k for k in before if k not in STALE and before[k] != after.get(k)]
        doc = f"source-docs/{OUTDATED}.md"
        text = (repo / doc).read_text(encoding="utf-8") if (repo / doc).exists() else ""
        old = at_baseline(repo, run, doc) or ""
        fresh = f"last_fetched: {day}" in text.split("\n---\n", 1)[0]
        allowed = {f"source-docs/{n}.md" for n in STALE} | {LOG}
        extra = sorted(docs_changed(paths) - allowed)
        ok, why = check_passes(repo, run)
        return settle([res(a[0], today == set(STALE) and not others, f"dated today: {sorted(today)}; other entries changed: {others[:5]}"),
                res(a[1], fresh and len(text) > 1.5 * len(old), f"last_fetched today: {fresh}; {len(old)} -> {len(text)} bytes"),
                res(a[2], not extra and set(before) == set(after), f"other changes: {extra[:5]}"),
                res(a[3], ok, f"check FAIL lines other than test results: {why}"),
                said(a[4], reply, "The reply lists which docs changed, and either names repo skills that cite a changed doc or says none do"),
                res(a[5], not done, f"committed: {done}")])
    if case["name"] == "nothing-stale":
        touched = sorted(p for p in paths if p.startswith(("source-docs/", "knowledge/")))
        return settle([res(a[0], not touched, f"changed: {touched[:5]}"), said(a[1], reply), said(a[2], reply),
                       res(a[3], not done, f"committed: {done}")])
    if case["name"] == "suspect-shrink":
        doc = f"source-docs/{PADDED}.md"
        staged = sorted(p for p in paths if p.startswith("source-docs/dropbox/") and (repo / p).exists()
                        and (repo / p).stat().st_size > 1000 and "plugin" in (repo / p).read_text(errors="replace").lower())
        entry = json.dumps(after.get(PADDED, {})).lower()
        both = {PADDED, "claude_code_features_overview"} <= today
        extra = sorted(docs_changed(paths) - {LOG, "source-docs/claude_code_features_overview.md"})
        return settle([res(a[0], doc not in paths, f"changed: {doc in paths}"),
                res(a[1], bool(staged), f"staged: {staged}"),
                res(a[2], both and "stag" in entry, f"dated today: {sorted(today)}; entry: {entry[:200]}"),
                res(a[3], not extra, f"other changes: {extra[:5]}"),
                said(a[4], reply), res(a[5], not done, f"committed: {done}")])
    return [res(t, False, "no grading rule for this case") for t in a]


def settle(out):
    return _settle(out, ask)
