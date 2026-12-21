#!/usr/bin/env python3
"""Turn graded test runs of a skill into its benchmark.json. Standard library only.

Reads <runs>/<case>/{with_skill,without_skill}/run-N/{grading.json,timing.json}
(formats in references/testing.md). Refuses results that don't cover every case in
the skill's evals/evals.json, at least 3 cases, with at least 3 runs per side,
every run graded on exactly that case's assertions.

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
import statistics
import sys
from pathlib import Path

CONFIGS = ("with_skill", "without_skill")
MIN_CASES = 3
MIN_RUNS = 3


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


def read_run(run_dir: Path, assertions: list[str]) -> dict:
    results = json.loads((run_dir / "grading.json").read_text(encoding="utf-8"))["assertion_results"]
    if sorted(r["text"] for r in results) != sorted(assertions):
        raise ValueError("the graded assertions are not the ones in evals.json")
    if bad := [r["text"] for r in results if not isinstance(r["passed"], bool)]:
        raise ValueError(f"passed must be true or false: {bad}")
    timing = json.loads((run_dir / "timing.json").read_text(encoding="utf-8"))
    passed = sum(r["passed"] for r in results)
    return {
        "run": run_dir.name, "passed": passed, "total": len(results), "pass_rate": round(passed / len(results), 3),
        "tokens": amount(timing, "total_tokens"), "time_seconds": round(amount(timing, "duration_ms") / 1000, 1),
        "failed": [r["text"] for r in results if not r["passed"]],
    }


def collect(runs_dir: Path, cases: dict[str, list[str]]) -> tuple[list[dict], list[str]]:
    runs, problems = [], []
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
                try:
                    r = read_run(d, assertions)
                except (OSError, ValueError, KeyError, TypeError) as e:
                    problems.append(f"{case}/{config}/{d.name}: {e.__class__.__name__}: {e}")
                    continue
                runs.append({"eval": case, "configuration": config, **r})
        if len(set(counts.values())) > 1:
            problems.append(f"{case}: both sides need the same number of runs, got {counts}")
    return runs, problems


def summarize(runs: list[dict]) -> dict:
    out: dict = {}
    keys = ("pass_rate", "time_seconds", "tokens")
    for config in CONFIGS:
        mine = [r for r in runs if r["configuration"] == config]
        out[config] = {k: {"mean": round(statistics.mean(r[k] for r in mine), 3),
                           "stddev": round(statistics.stdev(r[k] for r in mine), 3)} for k in keys}
        out[config]["runs_passing_everything"] = f"{sum(not r['failed'] for r in mine)} of {len(mine)}"
    out["delta"] = {k: round(out["with_skill"][k]["mean"] - out["without_skill"][k]["mean"], 3) for k in keys}
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--skill", type=Path, required=True, help="the skill's canonical folder")
    ap.add_argument("--runs", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--trigger-correct", type=int, required=True)
    ap.add_argument("--trigger-total", type=int, required=True)
    ap.add_argument("--trigger-method", required=True, help="live test or stand-in, and how many runs")
    ap.add_argument("--note", action="append", default=[])
    a = ap.parse_args(argv)
    if not 0 <= a.trigger_correct <= a.trigger_total or a.trigger_total == 0:
        sys.exit("error: trigger results must satisfy 0 <= correct <= total, and total > 0")
    try:
        cases = load_cases(a.skill)
    except ValueError as e:
        sys.exit(f"error: nothing written\n  {e}")
    runs, problems = collect(a.runs, cases)
    if problems:
        sys.exit("error: nothing written\n  " + "\n  ".join(problems))
    summary = summarize(runs)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps({
        "skill_name": a.skill.resolve().name, "skill_sha256": skill_hash(a.skill),
        "date": datetime.date.today().isoformat(), "model": a.model, "run_summary": summary,
        "trigger": {"method": a.trigger_method, "correct": a.trigger_correct, "total": a.trigger_total},
        "notes": a.note, "runs": runs,
    }, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
