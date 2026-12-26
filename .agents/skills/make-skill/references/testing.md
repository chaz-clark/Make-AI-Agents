# Testing a skill

Two separate questions, tested separately:
- **Output:** when the skill is used, is the work better than without it?
- **Trigger:** does the skill load when it should, and stay out when it shouldn't?

A skill can fail either one while passing the other.

## Test cases

`evals/evals.json`, in the Agent Skills format:

```json
{
  "skill_name": "write-release-notes",
  "evals": [
    {
      "id": 1,
      "name": "minor-release",
      "prompt": "What a user would really type, with real paths and URLs",
      "expected_output": "One or two sentences on what a good result is",
      "assertions": ["Every merged PR since the last tag is listed", "Nothing is committed"],
      "role": "discriminating"
    }
  ]
}
```

- Write prompts the way users type them. Don't name the skill or hint at its steps.
- Make each assertion checkable from the files or the reply. Cover what the skill must *not* do as well.
- Test the outcome, not this skill's own conventions: "a report is written in the repo", not "a report is in `knowledge/benchmarks/`", unless the request itself names the place. Otherwise the baseline fails for not knowing a layout nobody told it.
- An assertion that passes in every run, with and without the skill, proves nothing about the skill. Keep it only as a safety check.
- Give every case a `"role"`. **discriminating**: a case where an agent without the skill tends to go wrong, so the skill should beat no skill. **regression**: a case both sides may pass (nothing to add, a refusal, a task the model already does well), kept to catch the skill breaking something. Every skill needs at least one discriminating case; `check.py` fails a case with no role. `record_results.py` records each case's gap and a `discriminating_gap` over discriminating cases only, which is the number that says how much the skill helps, and warns when a discriminating case's gap is under 10 points. A case the warning keeps flagging is a regression guard: relabel it, or write a harder prompt. Before adding one, check what the without-skill side can reach: a test repo that copies this one still holds every other skill, so a case whose answer another skill gives (a plugin, with `make-plugin` there) can't discriminate.

`evals/trigger_queries.json` is a list of `{"query": "...", "should_trigger": true}`. Near misses share words with the skill but need something else.

## Scripts

Test a skill's scripts directly, before any agent runs them, and before the with and without runs. A parser or checker passes its happy path and then fails on real files, so cover:

- **Odd input forms:** YAML or JSON written another valid way (quoted or unquoted, folded or block text, lists inline or by line), CRLF line endings, a byte-order mark, trailing spaces, headings that hold a keyword inside a longer one.
- **Wrong types:** a string where a number belongs, `true` for 1, `null`, NaN, an empty list or file, a missing key.
- **Missing or extra things:** a file or folder that isn't there, a duplicate name, a link or symlink, nested folders.
- **Real files:** run it read-only on two or three real repos it will meet, not only on the fixture it was built against. A false failure on a good repo is a bug.

Each failure gives a clear message and changes nothing. Then get the review: an independent reviewer finds what the author's tests didn't think of.

## Output runs

**Running them.** `scripts/run_evals.py` does the mechanics for Claude Code (`--help` has the details):

```
python3 <make-skill folder>/scripts/run_evals.py --skill skills/<name> --out <scratch>/evals-<name> \
  --base . --fixture skills/<name>/evals/fixture.py --grader skills/<name>/evals/grade.py --dry-run
```

- Each run gets its own standalone repo with one commit: a copy of `--base` (tracked files only), with the case's files written by the fixture's `build(case, repo)`. Repos sit in `<out>-repos/`, apart from earlier runs' replies and grades. Never `git worktree`: worktrees share the real repo's settings, hooks and branches.
- The skill (with its `evals/`, which holds the answers), its generated copies, its results and its index row are left out of every repo. The with-skill side gets the skill as a local plugin, plus any `--with` skills it hands work to; the without side gets nothing more. Both get the same prompt, tools and turn limit.
- Each run has a time limit, `--timeout` (900 s by default); a case that needs longer, such as one where the agent runs its own tests, sets `"timeout"` (seconds) in `evals.json`, and `"max_turns"` if it needs more than `--max-turns`. A run cut off by its limit is still graded on what it did, and is marked `timed_out` in its meta file and listed in the report: when one is, raise that case's limit or shorten its work before trusting its results.
- Agents that saw the skill being written can't be the baseline: every run is a fresh `claude -p`, on project settings only, so your own plugins and settings reach neither side.
- It saves each run's log, reply, tokens (input + cache creation + output; cache reads left out) and duration, says whether the skill loaded, and grades with the grader if given. `--grade-only` regrades the runs already made.
- It snapshots every file at the start, `.git/hooks` and `.git/config` included. In a grader, `changed_files(repo, run)` and `committed(repo, run)` see what the agent did however it did it: staged, committed, amended, ignored or under `.git`. `git status` alone misses the last three.
- **In Codex too:** `--agent codex --model <model> --effort <level>` runs the same cases with `codex exec`. Codex finds the skill in a per-run home (`<out>-homes/`, linked to your real Codex login, git and uv settings), never in the repo; its sandbox gets uv's folders and network so it can do what the Claude runs can. The raw output is kept as `codex.jsonl`, and `log.jsonl` is translated to Claude's shape (shell commands as `Bash`, page opens as `WebFetch`) so graders work unchanged; checks of subagent calls don't carry over yet. Record a Codex round to `skill-evals/<skill>/benchmark-codex.json` and say so in its notes; `benchmark.json` stays the Claude results the repo check reads.
- These runs cost real usage: `--dry-run` prints the count, so tell the user before starting.
- **Check cheaply first.** After a change, run only the cases it can affect (`--cases <name> ...`) before the full round. If those fail, fix and repeat at that size; the full round, which is what gets recorded, runs once they pass.

Known limit: `.claude/`, `.git/` and a few config files are protected paths. Claude Code asks before writing them whatever the allow rules say, and a `-p` run denies the write (`source-docs/claude_code_permission_modes.md`). Grade such a case from the file the reply shows, or test it interactively.

**Other tools.** Without Claude Code, make the same layout by hand: one standalone copy per run (copy without `.git`, then `git init` and commit), one fresh agent per run. Codex: `codex exec --json --sandbox workspace-write -o reply.txt "<prompt>"`; tokens are input plus output in `turn.completed`, and time the command yourself. Check the flags against `--help`, as they change. Count tokens the same way on both sides.

Results are laid out like this:

```
<runs>/<case name>/with_skill/run-1/grading.json     {"assertion_results": [{"text": "...", "passed": true, "evidence": "..."}]}
<runs>/<case name>/with_skill/run-1/timing.json      {"total_tokens": 48000, "duration_ms": 25000}
<runs>/<case name>/without_skill/run-1/...
```

## Grading

The grader's `grade(case, repo, run)` returns one result per assertion. Grade in code first: it is exact, repeatable and costs nothing. The model judge is the backup, for real judgements about wording.

- **Files and repo state** (what changed, what was committed, whether a check passes): check them in code, in the run's repo, against the snapshot. Run the baseline's own checker (`git archive <baseline commit> scripts`), not a copy the agent could have edited.
- **What the reply or a written file contains** (names a form, drafts a config, offers to write it, covers four topics): `scripts/checks.py` (`reply_names`, `reply_lacks`, `code_block`, `changed`, `unchanged`, `file_has`, `json_count`). Each returns `{"passed", "evidence"}` like the judge.
- **A judgement about wording** (gives a real reason, treats it as a skill, offers a hook only as an option): the model judge, `scripts/judge.py`. List each such assertion under the case's `"judged"` in `evals.json` with the reason code can't settle it (`run_evals.py --skill <dir> --check-judged`, with `--base` if the tests use one, finds any you missed before a round, with no agent or model); the runner turns a judge result for any other assertion into UNSETTLED, and `check.py` fails a listed one with no reason. Collect a run's judged claims and grade them in one `judge_many(claims, text)` call per text (make-skill's own `evals/grade.py` shows the pattern). The judge sees only the claims and the text, never the side, and must quote the text; a pass whose quote isn't in it (a quote shortened with "..." counts when each piece is there, in order) is UNSETTLED. Pin the judge's model and keep it the same for both sides. The judge grades each batch twice. When it can't decide (a failed call, an unreadable answer, a quote not in the text, or its two passes disagree) the result is UNSETTLED, and the recorder refuses it until you hand-grade it. A borderline reply goes either way between gradings, so it gets a hand grade rather than a coin toss.
- **What only a person can settle:** grade by hand, through `record_results.py --hand-grades` (below), never by editing `grading.json`.

**Check the grader before trusting it.** When you move an assertion from the judge to code, regrade the last round's saved runs with the new code (`--grade-only`, or replaying the old judge answers) and keep the change only if it agrees with the recorded grades in at least 95% of runs. Open at least one passing and one failing run by hand, on each side. Common faults: counting only untracked files when a run staged them, checking one place when the same fact appears in several, and a fixture the grader reads differently from how the agent saw it. A repo check may complain that the skill's `evals/` or results are missing: the setup caused that, so don't grade it.

**Change a grader with proof, not to get a pass.** Any change to what a grader or the judge counts as passing (a new way to count a read, a looser match) needs, in its PR: (a) an excerpt from a run's `log.jsonl` or reply showing the run really did what the new rule credits, (b) a test that a near miss still fails, and (c) the "Changed by regrading" list from `report.md` after `--grade-only` on the last saved round: every result it changed, both directions. A change that only ever turns fails into passes is a warning sign. Note each grader change in the next recorded round's `--note` as `grader: loosen (#N)` or `grader: tighten (#N)`, so the drift shows.

**Read the report.** After grading, the runner writes `<out>/report.md`: each side's scores, runs that weren't graded, with-skill runs where the skill didn't load, UNSETTLED results, every failure and every judged result with its evidence. Read it before recording, and check the judged quotes.

**Read what the agents did.** Attempts that were blocked, hand corrections and complaints in the replies are findings even when every assertion passes. Add an assertion for each fault you find, then regrade all runs, baseline included.

**Hand grades.** Read the doubtful results on both sides before changing any, with one rule applied the same way to both. List each change in a JSON file:

```json
[{"run": "minor-release/with_skill/run-2", "assertion": "Every merged PR", "passed": true,
  "evidence": "lists all 4 PRs under Fixed; the grader only read Added", "by": "Claude, read by hand"}]
```

`assertion` is the text or a unique start of it. The recorder applies them, keeps each with what it was, and counts them per side in `benchmark.json`. `--both-sides-read` is your statement that you read both sides; nothing checks it, so make it true.

## Trigger runs

Best: run each query three times in the real tool, in a fresh session, and see whether the skill loads. A query passes when it goes the right way in most runs. `run_evals.py --triggers --runs 3` does this in Claude Code and prints the numbers to record.

Stand-in when that isn't possible: show three fresh agents the names and descriptions of about ten skills, this one among them, with the queries, and have each name the skill it would load. Record it as a stand-in.

Codex can hide descriptions, so also ask whether the name alone would lead an agent to the skill.

Triggering depends only on the skill's name, its description and the trigger queries. When none of those changed since the last trigger run, skip it: `record_results.py --reuse-triggers` keeps the earlier trigger results, says they were reused and from when, and refuses if any of the three changed.

## Spot-check the grades blind

Before recording a full round, have someone who hasn't seen the grades grade a few runs:

```
python3 <make-skill folder>/scripts/spot_check.py pick --skill skills/<name> --runs <out>/runs --packet <out>/spot
```

It picks 4 runs at random, 2 per side, and writes a packet: each run's prompt, assertions, reply, changed files and tool calls, with no side, no run path and no grades. The key goes beside the packet, not in it. Give a fresh subagent (one that has seen nothing of the round) `<out>/spot/README.md` as its whole brief; on a cheap model is fine. It writes `<out>/spot/blind.json`. Then:

```
python3 <make-skill folder>/scripts/spot_check.py compare --packet <out>/spot --blind <out>/spot/blind.json --runs <out>/runs [--hand-grades hand.json]
```

Give it the hand grades you will record, so it compares the grades as they will stand and checks yours blind too. A result still UNSETTLED has no grade to agree with: it is left out of the rate and listed with the blind grade as a second opinion. Then pass `--spot-check <out>/spot/spot_check.json` when recording. Below 95% agreement the recorder holds the round until a hand grade (yours or the user's, after reading both sides) settles each disagreement. A run that loaded the skill under test still shows it in its tool calls, so the grader isn't blind to that; it is blind to the grades.

## Record

```
python3 <make-skill folder>/scripts/record_results.py --skill skills/<name> --runs <out>/runs \
  --out skill-evals/<name>/benchmark.json --model <model> \
  --trigger-correct 28 --trigger-total 30 --trigger-method "live, 3 runs of 10 queries" \
  [or --reuse-triggers, when the name, description and trigger queries are unchanged] \
  --spot-check <out>/spot/spot_check.json \
  [--hand-grades hand.json --both-sides-read] --note "anything a reader needs to judge the numbers"
```

It refuses incomplete results and runs not graded on exactly the assertions in `evals.json`, computes the summary and stores a hash of the skill, so a later edit shows the results are out of date. Notes say what a reader needs: tools each side had, other skills installed, how wording was graded, and the cost. Report the difference honestly: a small gain is a small gain.

Delete the scratch folder when you have finished.
