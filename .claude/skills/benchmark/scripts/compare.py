#!/usr/bin/env python3
"""Decide whether a change helped: compare before and after measurements. Standard library only.

  python3 compare.py BEFORE.json AFTER.json --primary pass_rate \
      --better pass_rate=higher --better tokens=lower [--better time_seconds=lower]

Each file is either a make-skill benchmark.json (its runs' pass_rate, tokens and
time_seconds, with-skill side by default; --side without_skill to choose) or a plain
{"measure": [value per run, ...]} object. A measure gains or loses only when the means
differ by more than the larger of the two standard deviations, with at least 3 runs on
each side; otherwise it is "no clear change". The verdict is KEEP only when the primary
measure gains and no other measure is clearly worse. Exit 0 for KEEP, 1 for DROP, 2 for errors.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys

MIN_RUNS = 3


def runs(path: str, side: str) -> dict[str, list[float]]:
    data = json.load(open(path, encoding="utf-8"))
    if isinstance(data, dict) and "runs" in data:  # make-skill benchmark.json
        out: dict[str, list[float]] = {}
        for r in data["runs"]:
            if r.get("configuration") != side:
                continue
            res = r.get("result", r)
            for k in ("pass_rate", "tokens", "time_seconds"):
                if isinstance(res.get(k), (int, float)):
                    out.setdefault(k, []).append(float(res[k]))
        if not out:
            raise ValueError(f"{path}: no {side} runs")
        return out
    if isinstance(data, dict) and all(isinstance(v, list) for v in data.values()):
        return {k: [float(x) for x in v] for k, v in data.items()}
    raise ValueError(f"{path}: expected a benchmark.json or {{\"measure\": [values]}}")


def verdict(before: list[float], after: list[float], higher: bool) -> tuple[str, str]:
    mb, ma = statistics.mean(before), statistics.mean(after)
    sb = statistics.stdev(before) if len(before) > 1 else 0.0
    sa = statistics.stdev(after) if len(after) > 1 else 0.0
    delta = ma - mb
    line = f"{mb:.4g} -> {ma:.4g} (delta {delta:+.4g}; spread {max(sb, sa):.4g}; runs {len(before)}/{len(after)})"
    if len(before) < MIN_RUNS or len(after) < MIN_RUNS:
        return "too few runs", line
    if abs(delta) <= max(sb, sa) or delta == 0:
        return "no clear change", line
    return ("gain" if (delta > 0) == higher else "loss"), line


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("before")
    ap.add_argument("after")
    ap.add_argument("--primary", required=True, help="the measure the change is meant to improve")
    ap.add_argument("--better", action="append", default=[], metavar="MEASURE=higher|lower", required=True)
    ap.add_argument("--side", default="with_skill", help="for benchmark.json: which side's runs to use")
    a = ap.parse_args(argv)
    try:
        directions = {}
        for b in a.better:
            k, _, d = b.partition("=")
            if d not in ("higher", "lower"):
                raise ValueError(f"--better {b}: say higher or lower")
            directions[k] = d == "higher"
        if a.primary not in directions:
            raise ValueError(f"--primary {a.primary} needs a --better direction")
        before, after = runs(a.before, a.side), runs(a.after, a.side)
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    results = {}
    for k, higher in directions.items():
        if k not in before or k not in after:
            print(f"{k}: missing from {'before' if k not in before else 'after'}; not compared")
            if k == a.primary:
                print("DROP: the primary measure wasn't measured on both sides")
                return 1
            continue
        results[k] = verdict(before[k], after[k], higher)
        print(f"{k} ({'higher' if higher else 'lower'} is better): {results[k][0]}: {results[k][1]}")
    losses = [k for k, (v, _) in results.items() if v == "loss" and k != a.primary]
    if results[a.primary][0] == "gain" and not losses:
        print(f"KEEP: {a.primary} improved beyond the runs' spread and nothing else got clearly worse")
        return 0
    why = (f"{a.primary}: {results[a.primary][0]}" if results[a.primary][0] != "gain"
           else f"worse on {', '.join(losses)}")
    print(f"DROP: {why}")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
