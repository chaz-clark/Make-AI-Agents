---
title: CI Flow — Feeding the Constraint
description: How coding agents work when CI/testing, not code-writing, limits throughput. Theory of Constraints, buffer sizing, and selective test tiers.
sources:
  - Goldratt, "The Goal" (1984) — five focusing steps, drum-buffer-rope
  - Goldratt, "Critical Chain" (1997) — buffer zones and buffer management
  - https://martinfowler.com/articles/continuousIntegration.html
  - knowledge/trunk-based-development.md
last_updated: 2026-12-31
---

# CI Flow — Feeding the Constraint

Read this when several coding agents feed one CI/CD pipeline, or when a repo's CI takes longer than writing the change. With one coder per CI run, coding sets the pace. Once agents can write PRs faster than CI can verify them, **CI is the constraint**, and the work changes: the job is to keep the constraint busy with work that will pass, not to write more code.

## The model

- **Constraint** (bottleneck): the one step that limits how many changes reach `main` per day. An hour lost at the constraint is an hour lost for the whole system; an hour saved anywhere else is a mirage.
- **Throughput**: merged, verified PRs per day. The only number that counts.
- **WIP**: PRs written but not yet merged. Grows when upstream outruns the constraint; it is inventory, and it rots (rebases, conflicts, stale context).
- **Buffer**: the small, deliberate queue of ready-to-test PRs in front of the constraint, so it never starves.
- **Drum-buffer-rope**: the constraint is the *drum* (sets the pace), the buffer protects it, and the *rope* ties the start of new work to the drum. A coding agent starts a new ticket when the buffer has room, not when it is free.

## Identify the constraint (go and see, P-001)

Measure before naming it. For the last ~10 PRs, record time spent in each stage: ticket ready → coding → PR open → waiting for CI → CI running → review → merge.

- The constraint is where **work queues up in front of a busy step**. A step with a long queue in front of it and no idle time is the constraint; a step that is often idle is not.
- Long CI wall time alone is not proof. A 25-minute suite with nothing waiting is a long step, not a bottleneck. A 25-minute suite with four PRs queued behind it is.
- Check the usual impostors: human review waiting, flaky retries (look like CI load but are rework), merge conflicts from stale branches, runner concurrency limits.
- The constraint **moves**. After any change in step 4 below, measure again; review or ticket-writing may now be the drum.

## The five focusing steps

1. **Identify** the constraint (above).
2. **Exploit** it: get the most out of the existing CI time before buying more.
   - Run the cheap local checks (lint, type check, unit tests for changed code, `check.py`) before pushing. Every red CI run on a fixable mistake burns constraint time.
   - Cancel superseded runs when a newer commit lands on the same PR.
   - Push a PR only when it is ready to merge; draft pushes that trigger full CI spend constraint time on unfinished work.
   - Quarantine flaky tests with a ticket; a flake costs a full rerun at the constraint.
   - Run each PR's tests at its tier (below), not the full suite by default.
3. **Subordinate** everything else to it: coding agents pace themselves to CI.
   - Respect the WIP limit (buffer size, below). When the buffer is full, a free coding agent helps the constraint instead: reviews a queued PR, fixes a red one, rebases a stale one, de-flakes a test, or writes the next ticket's spec. It does not open another PR.
   - A red PR in the queue goes to the front of the fix line: it is blocking constraint capacity.
   - Keep PRs small and even-sized (P-005, Heijunka): a 3-file PR and a 40-file PR cost the same full-suite run but deliver very different value per CI minute.
4. **Elevate** the constraint, only after 2 and 3: shard or parallelise the suite, cache dependencies, add runners, speed up the slowest tests, add a merge queue. These cost money or engineering time; propose them with the measurements, and get a go (P-002).
5. **Repeat**: re-measure. If the constraint moved, go back to step 1; never let the old rules become the new constraint (inertia).

Improving a non-constraint (faster code agents, more coding agents) adds WIP and no throughput. Say so when asked to "add more agents".

## Right-sizing the buffer

The buffer is the count of PRs that are **green on local checks and waiting for CI**. Its job is to absorb upstream variation, so the constraint never idles while one coding agent hits a hard ticket.

- **Start size:** runners × 2. With one CI runner: 2 ready PRs queued, 1 running. Total WIP limit = running + buffer + PRs in review/fix.
- **Read it by zones** (thirds of the target size):
  - *Green* (full): healthy. If it stays green for days, shrink it by one; the extra PRs are just aging.
  - *Yellow* (partly drained): normal. Coding agents keep feeding it.
  - *Red* (empty or one left): act now. Pull the next ready ticket into coding; report it if it happens repeatedly.
- **Adjust from evidence, one step at a time:** CI idles with nothing ready → grow by one. PRs wait longer than ~2 CI cycles and start needing rebases → shrink by one.
- **Too big** shows up as rebases, conflicts, tests run against a stale `main`, and context lost by the time review comments arrive. **Too small** shows up as an idle constraint. Idle constraint time is the costlier of the two.

## Test tiers: always, selective, full

Each repo maps its test suites to tiers. The map lives in the repo's CI config (path filters, test markers) or a file its AGENTS.md names; that is the single source of truth, and agents read it rather than guess.

| Tier | Runs | Contents |
|---|---|---|
| **Always** | every PR, every push | build, lint, type check, repo checks, smoke tests, security/secret scan, tests for the files changed, contract tests on shared interfaces |
| **Selective** | a PR whose changed paths map to the category | per-area suites (e.g. `api`, `ui`, `data`, `skills`), integration tests for touched modules |
| **Full** | merge to `main` (or merge queue), nightly, before a release tag | everything, including slow end-to-end and cross-area suites |

Rules for choosing:

- **When unsure, widen.** A change whose blast radius is unclear runs the next tier up.
- **Shared things run full:** dependency files, CI config, build tooling, shared libraries, schemas, migrations, and the tier map itself.
- **Say what ran.** The PR body lists the tiers and categories run and those skipped with the reason. A skipped suite is "not run", never "passed".
- **A red full-tier run on `main` stops the line** (P-003): fix or revert before any new PR enters the buffer. Find which selective rule let it through and fix the map (P-004).
- Prefer cheap, fast tests at the front: the suites most likely to fail run first, so a doomed run fails in 2 minutes, not 25.

## What to report

When CI flow is the topic, or the buffer goes red repeatedly, report in numbers: current constraint and the evidence, buffer target and actual, WIP, CI minutes per merged PR, red-run rate and its causes. Propose one change at a time and measure it (PDCA).
