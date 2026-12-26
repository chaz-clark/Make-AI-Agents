#!/usr/bin/env python3
"""Blind spot check of a test round's grades (#94). Standard library only.

  python3 spot_check.py pick --skill skills/<name> --runs <out>/runs --packet <dir> [--n 4] [--seed N]
  python3 spot_check.py compare --packet <dir> --blind <dir>/blind.json --runs <out>/runs [--hand-grades hand.json]

pick chooses N runs at random, half from each side, and writes a packet a grader can read
without the recorded grades or the side's name (run paths are redacted; a run that loaded the
skill under test still shows it, which a grader can't help seeing): for each run an opaque id, the prompt, the
assertions, the reply, the files the run changed (with their text), its commits and a list of
its tool calls. The side and run go to key.json, which the blind grader must not open.

Give the packet to a fresh agent (a subagent that has seen nothing of the round) with
packet/README.md as its brief. It writes blind.json:
  [{"id": "s1", "assertion": "<text>", "passed": true, "evidence": "<what shows it>"}]

compare matches blind.json against each run's grading.json and writes spot_check.json:
how many assertions agree, and every disagreement. With --hand-grades (the file you give
record_results.py) a hand grade stands in for the recorded result, so the blind grader checks
the hand grades too. A result still UNSETTLED has no grade to agree with: it is left out of the
rate and listed under "unsettled" with the blind grade beside it. Pass it to record_results.py with
--spot-check: below 95% agreement the round isn't recorded until a hand grade settles
each disagreement.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import subprocess
import sys
from pathlib import Path

SIDES = ("with_skill", "without_skill")
BAR = 0.95
MAX_FILE = 4000

BRIEF = """# Blind grading

Grade each run in `runs/` against its assertions. Each folder holds `case.json` (the user's
prompt and the assertions), `reply.md` (the agent's final reply), `changes.md` (files it changed,
with their text, and any commits) and `tools.md` (the tool calls it made, in order).

You are not told how the run was made or how anyone else graded it. Don't look for that, and
don't open anything outside this folder except `../` paths the files name.

Grade every assertion of every run on what the files show. Write `blind.json` in this folder:
a JSON list of {"id": "<run folder>", "assertion": "<the assertion's exact text>",
"passed": true or false, "evidence": "<a short quote or fact from the files>"}.
"""


def snapshot_changes(run: Path) -> str:
    base = json.loads((run / "baseline.json").read_text())
    repo, before = Path(base["repo"]), base["files"]
    after = {}
    for p in repo.rglob("*"):
        rel = p.relative_to(repo).as_posix()
        if p.is_file() and not rel.startswith(".git/") and "__pycache__" not in rel:
            after[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    lines = []
    for rel in sorted(before.keys() | after.keys()):
        if before.get(rel) == after.get(rel):
            continue
        if rel not in after:
            lines.append(f"## {rel} (deleted)\n")
            continue
        text = (repo / rel).read_text(encoding="utf-8", errors="replace")
        cut = f"\n[... {len(text) - MAX_FILE} more characters]" if len(text) > MAX_FILE else ""
        lines.append(f"## {rel} ({'new' if rel not in before else 'changed'})\n\n```\n{text[:MAX_FILE]}{cut}\n```\n")
    log = subprocess.run(["git", "log", "--oneline", f"{base['commit']}..HEAD"], cwd=repo, capture_output=True, text=True).stdout
    lines.append("## Commits made during the run\n\n" + (log.strip() or "None.") + "\n")
    return "\n".join(lines) if len(lines) > 1 else "No files changed.\n\n" + lines[0]


def redact(text: str, run: Path) -> str:
    """Drop what names the side: the run's own paths and the test plugin's prefix."""
    repo = json.loads((run / "baseline.json").read_text())["repo"]
    return text.replace(repo + "/", "").replace(repo, ".").replace(str(run), "<run>").replace("eval-under-test:", "")


def tool_calls(run: Path) -> str:
    out = []
    for line in (run / "log.jsonl").read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            m = json.loads(line)
        except ValueError:
            continue
        for c in m.get("message", {}).get("content", []) if m.get("type") == "assistant" else []:
            if isinstance(c, dict) and c.get("type") == "tool_use":
                out.append(f"- {c.get('name')}: {json.dumps(c.get('input', {}))[:300]}")
    return redact("\n".join(out), run) or "None."


def pick(skill: Path, runs: Path, packet: Path, n: int, seed: int | None) -> list[dict]:
    cases = {str(c.get("name") or c["id"]): c for c in json.loads((skill / "evals/evals.json").read_text())["evals"]}
    rng = random.Random(seed)
    chosen = []
    for side in SIDES:
        pool = sorted(d for d in runs.glob(f"*/{side}/run-*") if (d / "grading.json").is_file() and d.parts[-3] in cases)
        if len(pool) < n // 2:
            raise ValueError(f"only {len(pool)} graded {side} runs; {n // 2} needed")
        chosen += rng.sample(pool, n // 2)
    rng.shuffle(chosen)
    if packet.exists() and any(packet.iterdir()):
        raise ValueError(f"{packet} is not empty")
    key = []
    for i, d in enumerate(chosen, 1):
        rid = f"s{i}"
        out = packet / "runs" / rid
        out.mkdir(parents=True)
        case = cases[d.parts[-3]]
        (out / "case.json").write_text(json.dumps({"prompt": case["prompt"], "assertions": case["assertions"]}, indent=1))
        (out / "reply.md").write_text(redact((d / "reply.md").read_text(encoding="utf-8"), d) if (d / "reply.md").is_file() else "")
        (out / "changes.md").write_text(redact(snapshot_changes(d), d))
        (out / "tools.md").write_text(tool_calls(d))
        key.append({"id": rid, "run": f"{d.parts[-3]}/{d.parts[-2]}/{d.parts[-1]}"})
    (packet / "README.md").write_text(BRIEF)
    (packet.parent / f"{packet.name}-key.json").write_text(json.dumps(key, indent=1))
    return key


def load_hand(path: Path | None) -> list[dict]:
    if path is None:
        return []
    items = json.loads(path.read_text())
    if not isinstance(items, list) or not all(isinstance(h, dict) and isinstance(h.get("passed"), bool)
                                              and h.get("run") and h.get("assertion") for h in items):
        raise ValueError(f"{path}: expected a JSON list of hand grades with run, assertion and passed")
    return items


def final_results(run: str, runs: Path, hand: list[dict]) -> dict[str, dict]:
    """The run's results as they will be recorded: grading.json, with any hand grade in its place."""
    results = {r["text"]: dict(r) for r in json.loads((runs / run / "grading.json").read_text())["assertion_results"]}
    for h in hand:
        if h["run"].strip("/") != run:
            continue
        hits = [t for t in results if t == h["assertion"]] or [t for t in results if t.startswith(h["assertion"])]
        if len(hits) != 1:
            raise ValueError(f"hand grade {run} / {h['assertion']!r:.80} matches {len(hits)} assertions; it must match one")
        results[hits[0]] = {"text": hits[0], "passed": h["passed"], "evidence": "hand grade: " + str(h.get("evidence", ""))}
    return results


def unsettled(r: dict) -> bool:
    return str(r.get("evidence", "")).startswith("UNSETTLED")


def compare(packet: Path, blind: Path, runs: Path, hand_grades: Path | None = None) -> dict:
    key = {k["id"]: k["run"] for k in json.loads((packet.parent / f"{packet.name}-key.json").read_text())}
    grades = json.loads(blind.read_text())
    if not isinstance(grades, list):
        raise ValueError(f"{blind}: expected a JSON list")
    hand = load_hand(hand_grades)
    final = {run: final_results(run, runs, hand) for run in key.values()}
    seen, agreed, off, open_ = set(), 0, [], []
    for g in grades:
        run = key.get(g.get("id"))
        if not run or not isinstance(g.get("passed"), bool):
            raise ValueError(f"{blind}: bad item {g!r:.200}")
        r = final[run].get(g.get("assertion"))
        if r is None:
            raise ValueError(f"{blind}: {g.get('assertion')!r:.80} is not an assertion of {run}")
        if (run, g["assertion"]) in seen:
            raise ValueError(f"{blind}: {run} / {g['assertion']!r:.80} is graded twice")
        seen.add((run, g["assertion"]))
        if unsettled(r):
            open_.append({"run": run, "assertion": g["assertion"], "blind": g["passed"],
                          "blind_evidence": str(g.get("evidence", ""))[:300]})
        elif r["passed"] == g["passed"]:
            agreed += 1
        else:
            off.append({"run": run, "assertion": g["assertion"], "recorded": r["passed"], "blind": g["passed"],
                        "recorded_evidence": str(r.get("evidence", ""))[:300], "blind_evidence": str(g.get("evidence", ""))[:300]})
    expected = {(run, t) for run, res in final.items() for t in res}
    if missing := sorted(expected - seen):
        raise ValueError(f"{blind}: {len(missing)} assertions not graded, e.g. {missing[0]}")
    total = len(seen) - len(open_)
    return {"runs": sorted(key.values()), "assertions": total, "agreed": agreed, "rate": round(agreed / total, 3) if total else 0.0,
            "bar": BAR, "disagreements": off, "unsettled": open_}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pick")
    p.add_argument("--skill", type=Path, required=True)
    p.add_argument("--runs", type=Path, required=True)
    p.add_argument("--packet", type=Path, required=True)
    p.add_argument("--n", type=int, default=4)
    p.add_argument("--seed", type=int)
    c = sub.add_parser("compare")
    c.add_argument("--packet", type=Path, required=True)
    c.add_argument("--blind", type=Path, required=True)
    c.add_argument("--runs", type=Path, required=True)
    c.add_argument("--hand-grades", type=Path, help="the hand grades you will give record_results.py")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "pick":
            if a.n < 2 or a.n % 2:
                raise ValueError("--n must be an even number, 2 or more")
            pick(a.skill, a.runs, a.packet, a.n, a.seed)
            print(f"packet: {a.packet} ({a.n} runs); brief: {a.packet / 'README.md'}; key: {a.packet.parent / (a.packet.name + '-key.json')}")
        else:
            res = compare(a.packet, a.blind, a.runs, a.hand_grades)
            (a.packet / "spot_check.json").write_text(json.dumps(res, indent=1) + "\n")
            print(f"agreement: {res['agreed']} of {res['assertions']} ({res['rate']:.1%}); bar {BAR:.0%}; "
                  f"disagreements: {len(res['disagreements'])}; left out as UNSETTLED: {len(res['unsettled'])}; written {a.packet / 'spot_check.json'}")
            return 0 if res["rate"] >= BAR else 1
    except (OSError, ValueError, KeyError) as e:
        sys.exit(f"error: {e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
