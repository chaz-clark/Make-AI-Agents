#!/usr/bin/env python3
"""Decide whether a change helped: compare before and after measurements. Standard library only.

  python3 compare.py BEFORE.json AFTER.json --primary pass_rate \
      --better pass_rate=higher --better tokens=lower [--better time_seconds=lower]

Each file is either a make-skill benchmark.json (its runs' pass_rate, tokens and
time_seconds, grouped by eval; with-skill side by default, --side without_skill to choose)
or a plain {"measure": [value per run, ...]} object (one group).

Each eval is compared with itself, so the spread is run-to-run noise, not how different
the tasks are. In each eval a measure gains or loses only when the means differ by more
than the noise: the larger standard deviation of the two sides, and at least a floor
(one assertion's worth of pass rate, or 5% of the baseline for anything else). A measure
is a loss if any eval loses, a gain if at least one eval gains and none loses.

KEEP only when the primary measure gains and no other measure is a loss. Exit 0 for KEEP,
1 for DROP, 2 when the input can't be compared (bad values, different evals on the two
sides, a measure missing, fewer than 3 runs per eval).
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import sys

MIN_RUNS = 3
RELATIVE_FLOOR = 0.05


class InputError(ValueError):
    pass


def number(v, where: str) -> float:
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        raise InputError(f"{where}: {v!r} isn't a finite number")
    return float(v)


def load(path: str, side: str) -> tuple[dict[str, dict[str, list[float]]], dict[str, float]]:
    """{measure: {eval: [values]}}, and {eval: assertions per run} where known."""
    try:
        data = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise InputError(f"{path}: {e}") from e
    out: dict[str, dict[str, list[float]]] = {}
    totals: dict[str, float] = {}
    if isinstance(data, dict) and isinstance(data.get("runs"), list):  # make-skill benchmark.json
        for i, r in enumerate(data["runs"]):
            if not isinstance(r, dict) or r.get("configuration") != side:
                continue
            res = r.get("result") or r
            group = str(r.get("eval", "all"))
            for k in ("pass_rate", "tokens", "time_seconds"):
                if k in res:
                    out.setdefault(k, {}).setdefault(group, []).append(number(res[k], f"{path} run {i} {k}"))
            if isinstance(res.get("total"), int) and res["total"] > 0:
                totals[group] = res["total"]
        if not out:
            raise InputError(f"{path}: no {side} runs")
        return out, totals
    if isinstance(data, dict) and data and all(isinstance(v, list) for v in data.values()):
        for k, vs in data.items():
            if not vs:
                raise InputError(f"{path}: {k} has no values")
            out[k] = {"all": [number(v, f"{path} {k}") for v in vs]}
        return out, totals
    raise InputError(f"{path}: expected a benchmark.json or {{\"measure\": [values]}}")


def group_verdict(before: list[float], after: list[float], higher: bool, floor: float) -> tuple[str, str]:
    mb, ma = statistics.mean(before), statistics.mean(after)
    noise = max(statistics.stdev(before), statistics.stdev(after), floor)
    delta = ma - mb
    line = f"{mb:.4g} -> {ma:.4g} (delta {delta:+.4g}; noise {noise:.3g})"
    if abs(delta) <= noise:
        return "no clear change", line
    return ("gain" if (delta > 0) == higher else "loss"), line


def compare(before, after, totals, measure: str, higher: bool) -> tuple[str, list[str]]:
    if set(before) != set(after):
        raise InputError(f"{measure}: the two sides ran different evals ({sorted(before)} vs {sorted(after)})")
    lines, verdicts = [], []
    for g in sorted(before):
        b, a = before[g], after[g]
        if len(b) < MIN_RUNS or len(a) < MIN_RUNS:
            raise InputError(f"{measure} in {g}: {len(b)} and {len(a)} runs; need at least {MIN_RUNS} on each side")
        floor = (1 / totals[g]) if measure == "pass_rate" and g in totals else RELATIVE_FLOOR * abs(statistics.mean(b))
        if measure == "pass_rate" and g not in totals:
            floor = max(floor, 0.05)
        v, line = group_verdict(b, a, higher, floor)
        verdicts.append(v)
        lines.append(f"  {g}: {v}: {line}")
    overall = "loss" if "loss" in verdicts else "gain" if "gain" in verdicts else "no clear change"
    return overall, lines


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
                raise InputError(f"--better {b}: say higher or lower")
            directions[k] = d == "higher"
        if a.primary not in directions:
            raise InputError(f"--primary {a.primary} needs a --better direction")
        (before, totals), (after, _) = load(a.before, a.side), load(a.after, a.side)
        results = {}
        for k, higher in directions.items():
            if k not in before or k not in after:
                raise InputError(f"{k} is missing from the {'before' if k not in before else 'after'} file")
            results[k] = compare(before[k], after[k], totals, k, higher)
    except (InputError, statistics.StatisticsError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    for k, (v, lines) in results.items():
        print(f"{k} ({'higher' if directions[k] else 'lower'} is better): {v}")
        print("\n".join(lines))
    losses = [k for k, (v, _) in results.items() if v == "loss" and k != a.primary]
    if results[a.primary][0] == "gain" and not losses:
        print(f"KEEP: {a.primary} improved beyond run-to-run noise and nothing got clearly worse")
        return 0
    why = f"{a.primary}: {results[a.primary][0]}" if results[a.primary][0] != "gain" else f"worse on {', '.join(losses)}"
    print(f"DROP: {why}")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
