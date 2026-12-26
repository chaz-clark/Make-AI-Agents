#!/usr/bin/env python3
"""Turn graded test runs of a skill into its benchmark.json. Standard library only.

Reads <runs>/<case>/{with_skill,without_skill}/run-N/{grading.json,timing.json}
(formats in references/testing.md). Refuses results that don't cover every case in
the skill's evals/evals.json, at least 3 cases, with at least 3 runs per side,
every run graded on exactly that case's assertions.

Hand grades: --hand-grades FILE, a JSON list of
  {"run": "<case>/<side>/run-N", "assertion": "<its text, or a unique start of it>",
   "passed": true, "evidence": "<what the run shows>", "by": "<who graded it>"}
Each overrides that run's grading.json result and is kept in benchmark.json. Read the
doubtful results on BOTH sides before overriding any, and say so with --both-sides-read (your
own statement; nothing checks it). A result whose evidence starts with UNSETTLED (judge.py
couldn't decide) is refused until a hand grade covers it.

Spot check: --spot-check <packet>/spot_check.json from spot_check.py (a blind regrade of a few
random runs). Agreement is recorded; below 95% each disagreement needs a hand grade first.

Trigger results: --trigger-correct/--trigger-total/--trigger-method from a trigger run, or
--reuse-triggers to keep the ones already in --out. Reuse is allowed only when what triggering
depends on is unchanged: the skill's name and description and evals/trigger_queries.json
(recorded as trigger.inputs_sha256). The reused block says so and keeps its original date.

Usage:
  python3 record_results.py --skill skills/<name> --runs <dir> \\
      --out skill-evals/<name>/benchmark.json --model <model> \\
      --trigger-correct 28 --trigger-total 30 --trigger-method "live, 3 runs of 10 queries"
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import math
import re
import statistics
import sys
from pathlib import Path

CONFIGS = ("with_skill", "without_skill")
MIN_CASES = 3
MIN_RUNS = 3


def trigger_inputs_hash(skill_dir: Path) -> str:
    """What a trigger test depends on: the frontmatter name and description, and the trigger queries."""
    text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    head = text.split("\n---", 1)[0]
    fields = [m.group(0).strip() for m in re.finditer(r"^(name|description):.*$", head, re.M)]
    queries = skill_dir / "evals" / "trigger_queries.json"
    h = hashlib.sha256("\n".join(fields).encode())
    h.update(queries.read_bytes() if queries.is_file() else b"")
    return h.hexdigest()


def reused_trigger(out: Path, current: str) -> dict:
    try:
        old = json.loads(out.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise ValueError(f"--reuse-triggers needs earlier results at {out}: {e}")
    t = old.get("trigger") or {}
    if t.get("inputs_sha256") != current:
        raise ValueError("--reuse-triggers: the description or trigger queries changed since the last trigger run"
                         if t.get("inputs_sha256") else
                         "--reuse-triggers: the earlier results don't record what their trigger run tested; run the trigger tests")
    first = t.get("reused_from") or old.get("date")
    return {**t, "reused_from": first,
            "method": t["method"] if t.get("reused_from") else f"{t['method']} (run {first}; reused: description and trigger queries unchanged)"}


def skill_hash(skill_dir: Path) -> str:
    """Same hash as Make-AI-Agents' scripts/check.py: every file except evals/."""
    h = hashlib.sha256()
    for p in sorted(skill_dir.rglob("*")):
        rel = p.relative_to(skill_dir)
        if p.is_file() and rel.parts[0] != "evals" and not {"__pycache__", ".DS_Store"} & set(rel.parts):
            h.update(rel.as_posix().encode() + b"\0" + p.read_bytes() + b"\0")
    return h.hexdigest()


def load_cases(skill_dir: Path) -> dict[str, list[str]]:
    """Case name -> its assertions. Raises ValueError with a clear message."""
    path = skill_dir / "evals" / "evals.json"
    try:
        evals = json.loads(path.read_text(encoding="utf-8"))["evals"]
        pairs = [(str(e.get("name") or e["id"]), list(e.get("assertions") or [])) for e in evals]
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        raise ValueError(f"cannot read test cases from {path}: {e.__class__.__name__}: {e}") from e
    names = [n for n, _ in pairs]
    if dupes := sorted({n for n in names if names.count(n) > 1}):
        raise ValueError(f"{path}: case names used more than once: {dupes}")
    if empty := [n for n, a in pairs if not a]:
        raise ValueError(f"{path}: cases without assertions: {empty}")
    return dict(pairs)


def amount(timing: dict, key: str) -> float:
    v = timing[key]
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0:
        raise ValueError(f"{key} must be a number above 0, got {v!r}")
    return v


def load_hand_grades(path: Path, cases: dict[str, list[str]]) -> dict[tuple[str, str], dict]:
    """(run key, assertion text) -> override. Raises ValueError with a clear message."""
    try:
        items = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise ValueError(f"cannot read hand grades from {path}: {e}") from e
    if not isinstance(items, list):
        raise ValueError(f"{path}: expected a JSON list")
    out: dict[tuple[str, str], dict] = {}
    for i, h in enumerate(items):
        where = f"{path} item {i + 1}"
        if not isinstance(h, dict) or not all(isinstance(h.get(k), str) and h[k].strip() for k in ("run", "assertion", "evidence", "by")):
            raise ValueError(f"{where}: needs run, assertion, evidence and by as text")
        if not isinstance(h.get("passed"), bool):
            raise ValueError(f"{where}: passed must be true or false")
        parts = h["run"].strip("/").split("/")
        if len(parts) != 3 or parts[0] not in cases or parts[1] not in CONFIGS or not parts[2].startswith("run-"):
            raise ValueError(f"{where}: run must be <case>/<side>/run-N for a case in evals.json, got {h['run']!r}")
        matches = [a for a in cases[parts[0]] if a == h["assertion"]] or [a for a in cases[parts[0]] if a.startswith(h["assertion"])]
        if len(matches) != 1:
            raise ValueError(f"{where}: {h['assertion']!r} matches {len(matches)} assertions of {parts[0]}; it must match one")
        key = ("/".join(parts), matches[0])
        if key in out:
            raise ValueError(f"{where}: {key[0]} / {matches[0]!r} is hand-graded twice")
        out[key] = {"passed": h["passed"], "evidence": h["evidence"], "by": h["by"]}
    return out


def read_run(run_dir: Path, assertions: list[str], overrides: dict[str, dict] | None = None) -> dict:
    results = json.loads((run_dir / "grading.json").read_text(encoding="utf-8"))["assertion_results"]
    if sorted(r["text"] for r in results) != sorted(assertions):
        raise ValueError("the graded assertions are not the ones in evals.json")
    hand = []
    for r in results:
        if (o := (overrides or {}).get(r["text"])) is not None:
            hand.append({"assertion": r["text"], "was": r["passed"], "now": o["passed"], "evidence": o["evidence"], "by": o["by"]})
            r["passed"] = o["passed"]
    if open_ := [r["text"] for r in results if r["text"] not in (overrides or {}) and str(r.get("evidence", "")).startswith("UNSETTLED")]:
        raise ValueError(f"the judge left these unsettled; hand-grade them: {open_}")
    if bad := [r["text"] for r in results if not isinstance(r["passed"], bool)]:
        raise ValueError(f"passed must be true or false: {bad}")
    timing = json.loads((run_dir / "timing.json").read_text(encoding="utf-8"))
    passed = sum(r["passed"] for r in results)
    return {
        "run": run_dir.name, "passed": passed, "total": len(results), "pass_rate": round(passed / len(results), 3),
        "tokens": amount(timing, "total_tokens"), "time_seconds": round(amount(timing, "duration_ms") / 1000, 1),
        "failed": [r["text"] for r in results if not r["passed"]],
        **({"hand_graded": hand} if hand else {}),
    }


def collect(runs_dir: Path, cases: dict[str, list[str]], hand: dict | None = None) -> tuple[list[dict], list[str]]:
    runs, problems, used = [], [], set()
    hand = hand or {}
    if len(cases) < MIN_CASES:
        problems.append(f"evals.json has {len(cases)} cases; at least {MIN_CASES} are needed")
    for case, assertions in cases.items():
        counts = {}
        for config in CONFIGS:
            dirs = sorted((runs_dir / case / config).glob("run-*"))
            counts[config] = len(dirs)
            if len(dirs) < MIN_RUNS:
                problems.append(f"{case}/{config}: {len(dirs)} runs; at least {MIN_RUNS} are needed")
            for d in dirs:
                key = f"{case}/{config}/{d.name}"
                mine = {a: o for (k, a), o in hand.items() if k == key}
                used |= {(key, a) for a in mine}
                try:
                    r = read_run(d, assertions, mine)
                except (OSError, ValueError, KeyError, TypeError) as e:
                    problems.append(f"{case}/{config}/{d.name}: {e.__class__.__name__}: {e}")
                    continue
                runs.append({"eval": case, "configuration": config, **r})
        if len(set(counts.values())) > 1:
            problems.append(f"{case}: both sides need the same number of runs, got {counts}")
    if unused := sorted(k for k, _ in set(hand) - used):
        problems.append(f"hand grades for runs that don't exist: {unused}")
    return runs, problems


ROLES = ("discriminating", "regression")
SPOT_BAR = 0.95  # a blind spot check agreeing less than this holds the round until each disagreement is hand-graded
MIN_GAP = 0.10  # a discriminating case whose with-vs-without gap is smaller looks like a regression guard


def load_roles(skill_dir: Path) -> dict[str, str]:
    """Each case's role in evals.json: "discriminating" (the skill should beat no skill) or "regression"
    (both sides may pass; it guards against breaking). Only discriminating cases count toward the gap (#95)."""
    evals = json.loads((skill_dir / "evals" / "evals.json").read_text(encoding="utf-8"))["evals"]
    return {str(e.get("name") or e["id"]): e.get("role", "") for e in evals}


def by_case(runs: list[dict], roles: dict[str, str]) -> dict:
    out = {}
    for case in dict.fromkeys(r["eval"] for r in runs):
        rate = {c: statistics.mean(r["pass_rate"] for r in runs if r["eval"] == case and r["configuration"] == c) for c in CONFIGS}
        out[case] = {"role": roles.get(case, ""), "with_skill": round(rate["with_skill"], 3),
                     "without_skill": round(rate["without_skill"], 3), "gap": round(rate["with_skill"] - rate["without_skill"], 3)}
    return out


def summarize(runs: list[dict], roles: dict[str, str] | None = None) -> dict:
    out: dict = {}
    keys = ("pass_rate", "time_seconds", "tokens")
    for config in CONFIGS:
        mine = [r for r in runs if r["configuration"] == config]
        out[config] = {k: {"mean": round(statistics.mean(r[k] for r in mine), 3),
                           "stddev": round(statistics.stdev(r[k] for r in mine), 3)} for k in keys}
        out[config]["runs_passing_everything"] = f"{sum(not r['failed'] for r in mine)} of {len(mine)}"
    out["delta"] = {k: round(out["with_skill"][k]["mean"] - out["without_skill"][k]["mean"], 3) for k in keys}
    if roles is not None:
        cases = by_case(runs, roles)
        disc = [c for c, v in cases.items() if v["role"] == "discriminating"]
        out["by_case"] = cases
        out["discriminating_gap"] = round(statistics.mean(cases[c]["gap"] for c in disc), 3) if disc else None
    return out


def role_warnings(summary: dict) -> list[str]:
    cases = summary.get("by_case", {})
    out = [f"{c}: a discriminating case with a gap of {v['gap']:+.0%}; it may be a regression guard" for c, v in cases.items()
           if v["role"] == "discriminating" and v["gap"] < MIN_GAP]
    if cases and summary.get("discriminating_gap") is None:
        out.append("no discriminating case: these results show the skill breaks nothing, not that it helps")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--skill", type=Path, required=True, help="the skill's canonical folder")
    ap.add_argument("--runs", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--trigger-correct", type=int)
    ap.add_argument("--trigger-total", type=int)
    ap.add_argument("--trigger-method", help="live test or stand-in, and how many runs")
    ap.add_argument("--reuse-triggers", action="store_true",
                    help="keep the trigger results already in --out (allowed only if the description and trigger queries are unchanged)")
    ap.add_argument("--note", action="append", default=[])
    ap.add_argument("--hand-grades", type=Path, help="a JSON list of hand grades (format above)")
    ap.add_argument("--spot-check", type=Path, help="spot_check.json from spot_check.py compare (a blind regrade of a few runs)")
    ap.add_argument("--both-sides-read", action="store_true",
                    help="you read the doubtful results on both sides before hand-grading any")
    a = ap.parse_args(argv)
    given = [x is not None for x in (a.trigger_correct, a.trigger_total, a.trigger_method)]
    if a.reuse_triggers == any(given) or (not a.reuse_triggers and not all(given)):
        sys.exit("error: give --trigger-correct, --trigger-total and --trigger-method, or --reuse-triggers alone")
    current = trigger_inputs_hash(a.skill)
    if a.reuse_triggers:
        try:
            trigger = reused_trigger(a.out, current)
        except ValueError as e:
            sys.exit(f"error: nothing written\n  {e}")
    else:
        if not 0 <= a.trigger_correct <= a.trigger_total or a.trigger_total == 0:
            sys.exit("error: trigger results must satisfy 0 <= correct <= total, and total > 0")
        trigger = {"method": a.trigger_method, "correct": a.trigger_correct, "total": a.trigger_total, "inputs_sha256": current}
    try:
        cases = load_cases(a.skill)
    except ValueError as e:
        sys.exit(f"error: nothing written\n  {e}")
    hand = {}
    if a.hand_grades:
        if not a.both_sides_read:
            sys.exit("error: nothing written\n  hand grades need --both-sides-read: read the doubtful results on both sides first")
        try:
            hand = load_hand_grades(a.hand_grades, cases)
        except ValueError as e:
            sys.exit(f"error: nothing written\n  {e}")
    runs, problems = collect(a.runs, cases, hand)
    spot = None
    if a.spot_check:
        try:
            spot = json.loads(a.spot_check.read_text(encoding="utf-8"))
            rate, off = float(spot["rate"]), spot["disagreements"]
        except (OSError, ValueError, KeyError, TypeError) as e:
            sys.exit(f"error: nothing written\n  cannot read the spot check {a.spot_check}: {e}")
        if rate < SPOT_BAR and (open_ := [d for d in off if (d["run"], d["assertion"]) not in hand]):
            problems.append(f"the blind spot check agreed on {rate:.1%} (bar {SPOT_BAR:.0%}); hand-grade each disagreement first: "
                            + "; ".join(f"{d['run']}: {d['assertion'][:60]}" for d in open_))
    if problems:
        sys.exit("error: nothing written\n  " + "\n  ".join(problems))
    summary = summarize(runs, load_roles(a.skill))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps({
        "skill_name": a.skill.resolve().name, "skill_sha256": skill_hash(a.skill),
        "date": datetime.date.today().isoformat(), "model": a.model, "run_summary": summary,
        "trigger": trigger,
        "notes": a.note,
        **({"spot_check": {k: spot[k] for k in ("runs", "assertions", "agreed", "rate")} | {"disagreements": len(spot["disagreements"])}}
           if spot else {}),
        **({"hand_grades": {"both_sides_read": True, "by_side": {c: {
            "graded": sum(len(r.get("hand_graded", [])) for r in runs if r["configuration"] == c),
            "changed": sum(h["was"] != h["now"] for r in runs if r["configuration"] == c for h in r.get("hand_graded", []))}
            for c in CONFIGS}}} if hand else {}),
        "runs": runs,
    }, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    if spot:
        print(f"spot check: {spot['agreed']} of {spot['assertions']} agree ({float(spot['rate']):.1%})")
    elif not a.spot_check:
        print("warning: no blind spot check (spot_check.py); the grades are the grader's alone", file=sys.stderr)
    for w in role_warnings(summary):
        print(f"warning: {w}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
