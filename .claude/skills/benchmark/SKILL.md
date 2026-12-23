---
name: benchmark
description: Compare how we do something (a skill, an agent, a document, a process) with the best examples elsewhere, then improve ours one tested change at a time, the Toyota way. Use when asked to benchmark, compare against best practice or other projects, learn from how others do it, or check whether a change from such a comparison helped. Not for plain research with no change to ours (research), or for testing a new skill (make-skill).
license: MIT
metadata:
  owner-agent: make-ai-agents
  goal: Improve our skills and agents from the best outside examples, keeping only changes that measurably help.
---

# Benchmark

Learning from the best works only if we know where we stand, read the real thing, and keep a change only when it helps. The discipline in `knowledge/behavioral-discipline.md` applies, above all P-001 (read before claiming), P-009 (reflect and spread lessons) and P-011 (the quality loop).

Write everything to one report, `knowledge/benchmarks/YYYY-MM-DD-<topic>.md` (format in [references/report.md](references/report.md)), section by section as you go.

## 1. Measure ours first

Before reading any outside example, measure how we do it today. Pick 1 to 3 measures that matter for the goal, with a direction (higher or lower is better):
- **A skill:** its test results (`skill-evals/<skill>/benchmark.json` from `make-skill`): pass rate, tokens, time. If it has none, build its tests first with `make-skill`.
- **A document or AGENTS.md:** its checker's results, size, and how a fresh agent does on 2 or 3 real tasks with it.
- **A process:** time taken, defects found later, steps needing a person.

Record the numbers, how you got them, and the runs behind them (at least 3 per measure, so noise shows). Don't change anything yet.

Done when: the report's Baseline section has numbers and the method to reproduce them.

## 2. Go and see (genchi genbutsu)

Find the best examples: the vendors' own docs and the best public repos or projects doing the same job. Read them at the source. Run the `research` skill for the reading, with the question "how do the best examples do <job>, and what results do they report?", and save its notes beside the report. Every practice you compare against must cite its primary source (official docs, the project's own files, a spec). A blog post or summary is a pointer to the source, never the source.

Done when: the report's Sources section lists each example with its primary-source link and what it does differently.

## 3. Name each gap and its cause (5 whys)

For each difference that could matter to our measures, write the gap in one line, then ask "why?" until you reach a cause we can change (usually 3 to 5 times). Drop differences that are only style, or that serve a goal we don't have.

Done when: each gap has a root cause and a candidate change.

## 4. Change one thing, small (PDCA)

Rank the candidates by expected gain against cost. Take the top one, and adapt the idea to our goal and limits rather than copying the whole practice. Ask go / no-go before changing anything, naming the file and the change. Then, one change at a time:
- **Plan:** the change, and the result you expect on each measure.
- **Do:** make it on a branch or in a copy.
- **Check:** rerun the same measurement as the baseline, same method and run count.
- **Act:** decide with `scripts/compare.py` (below).

Never bundle two changes into one trial: a gain could come from either, and a loss in one hides a gain in the other.

Done when: the trial's before and after numbers are in the report.

## 5. Keep it only if the numbers improve

Run this skill's `scripts/compare.py` (from the repo root, `skills/benchmark/scripts/compare.py`):

    python3 skills/benchmark/scripts/compare.py BEFORE.json AFTER.json \
        --primary pass_rate --better pass_rate=higher --better tokens=lower

Each file is a `benchmark.json` from `make-skill`, or `{"measure": [run values]}`. Both must come from the same tests, with at least 3 runs each. It compares each test case with itself, counts a difference only when it is larger than run-to-run noise (with a floor, so identical runs don't turn a tiny change into a gain), and says **keep** only when the primary measure gains and nothing else is clearly worse. Exit code 2 means the inputs can't be compared: fix the measurement, don't read it as a drop.

- **Keep:** commit the change by the repo's rules, and record the lesson with `record-lesson` in `knowledge/learned/`: the practice, its source, and the measured gain.
- **Drop:** undo the change, and list it in the report's Rejected section with the numbers and the reason.

Then take the next candidate from step 4, or stop when the rest aren't worth their cost.

Done when: every trial is kept with a lesson or rejected with a reason.

## 6. Spread it (yokoten)

For each kept change, name the other skills, agents or repos with the same gap. Recommend the change for each; don't apply it there without a go, and leave other repos to their owners (a handoff, through `handle-handoff`, if they need one).

Done when: the report's Spread section lists where else the lesson applies, and the user has the report.

<!-- GENERATED by scripts/generate_adapters.py from skills/benchmark/SKILL.md. Edit the canonical file and regenerate; edits here are overwritten. -->
