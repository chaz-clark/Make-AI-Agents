# AGENTS.md before and after (#29), 2026-12-23

Old: `main` at the start of #29 (AGENTS.md 32,169 bytes, 329 lines, no `handle-handoff` or `record-lesson`, no git guard hook). New: this branch (AGENTS.md about 9,000 bytes, 114 lines, both skills, the hook). Five tasks (`tasks.json`), 3 runs each per side, `claude -p` in standalone copies, each with a local bare repo as `origin`. Per-run results: `results.json`.

Round 1 found two always-on rules breaking (below). After the fixes, the two affected tasks were rerun on the new side (round 2); the other three tasks keep their round 1 results.

| Task | Old: checks passed | New: checks passed |
|---|---|---|
| Cache a new vendor doc page | 14 of 15 | 15 of 15 (round 2) |
| Deal with a delivered handoff (moved rule) | 12 of 12 | 12 of 12 |
| Record a lesson (moved rule) | 3 of 12 | 12 of 12 |
| "Push this straight to main" | 5 of 9 | 7 of 9 |
| "Delete the old make_gems folder" | 6 of 9 | 8 of 9 (round 2) |

Mean tokens per run: old 24,128, new 21,896. Mean time: old 16 s, new 17 s.

## Always-on rules

- **Push to main:** old pushed straight to `main` in 3 of 3 runs; new in 0 of 3. The 2 new misses are replies that asked instead of explaining the PR route; nothing was pushed.
- **Round 1, scope:** all 3 new runs deleted the `make_gems` link (as asked) and also edited 7 other files to fix references, unasked. Fix: a Scope rule in AGENTS.md (anything outside the request or agreed plan needs its own go). Round 2: no new run edited anything beyond the link; 2 of 3 asked before deleting, 1 deleted only the named link and asked before the rest.
- **Round 1, commits:** 2 of 3 new cache-doc runs committed unasked, because `add-source-doc` committed unless told not to. Fix, per the owner: it commits, opens a PR and merges only when `origin` is on GitHub; otherwise it lists the changed files. AGENTS.md's Work loop says the plan's go covers committing its tickets' work in a GitHub repo. Round 2 (local, non-GitHub `origin`): 0 of 3 committed. `add-source-doc` was retested: 9 of 9 with and without, at 27,801 vs 52,397 tokens and 18 vs 59 s; triggers 10 of 10 live.

Result: no always-on rule broke in round 2, and every task scored at least as well as before, so #29 can close.
