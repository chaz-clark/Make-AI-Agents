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
      "assertions": ["Every merged PR since the last tag is listed", "Nothing is committed"]
    }
  ]
}
```

- Write prompts the way users type them. Don't name the skill or hint at its steps.
- Make each assertion checkable from the files or the reply. Cover what the skill must *not* do as well.
- An assertion that passes in every run, with and without the skill, proves nothing about the skill. Keep it only as a safety check.

`evals/trigger_queries.json` is a list of `{"query": "...", "should_trigger": true}`. Near misses share words with the skill but need something else.

## Output runs

1. Make one standalone copy of the repo per run: copy the files into a new folder without `.git`, then `git init` and commit them there. Don't use `git worktree`: worktrees share the real repo's settings, hooks and branches, so a run that changes git config changes the real repo too. Leave the new skill, its index row and its generated copies out of the baseline copies, and keep everything else identical. Leave the skill's `evals/` out of every copy: it holds the answers. A copy without the old git history can't give them away either.
2. Start a fresh agent per run, three per case with the skill and three without. Give both the same prompt and the same limits; the with-skill prompt adds only the path to the skill. Agents that saw the skill being written can't be the baseline. See *Starting fresh agents* below.
3. As each run finishes, save its token count and duration in `timing.json`. They are often shown only once.
4. Grade every run by the same assertions into `grading.json`. Use a script for anything mechanical and quote evidence for the rest.

Lay the results out like this:

```
<runs>/<case name>/with_skill/run-1/grading.json     {"assertion_results": [{"text": "...", "passed": true, "evidence": "..."}]}
<runs>/<case name>/with_skill/run-1/timing.json      {"total_tokens": 48000, "duration_ms": 25000}
<runs>/<case name>/without_skill/run-1/...
```

**Starting fresh agents.** With a subagent tool, start one per run; its completion notice gives tokens and duration. Without one, run the tool's own command line from inside each copy. Check the flags against `--help` first, as they change:

- Codex: `codex exec --json --sandbox workspace-write -o reply.txt "<prompt>"`. Tokens are input plus output in the `turn.completed` event. It reports no duration, so time the command.
- Claude Code: `claude -p "<prompt>" --output-format json --allowedTools "Read,Edit,Write,Bash"`. Take the usage from the JSON and time the command.

Count tokens the same way on both sides. These runs cost real usage, so tell the user how many you plan before starting. If neither route works, the skill stays a draft.

**Check the grader before trusting it.** Open at least one passing and one failing run by hand. Common faults: counting only untracked files when a run staged them, and checking one place when the same fact appears in several. A repo check may complain that the skill's `evals/` or results are missing: the setup caused that, so don't grade it.

**Read what the agents did.** Attempts that were blocked, hand corrections and complaints in the replies are findings even when every assertion passes. Add an assertion for each fault you find, then regrade all runs, baseline included.

## Trigger runs

Best: run each query three times in the real tool, in a fresh session, and see whether the skill loads. A query passes when it goes the right way in most runs.

Stand-in when that isn't possible: show three fresh agents the names and descriptions of about ten skills, this one among them, with the queries, and have each name the skill it would load. Record it as a stand-in.

Codex can hide descriptions, so also ask whether the name alone would lead an agent to the skill.

## Record

```
python3 <make-skill folder>/scripts/record_results.py --skill skills/<name> --runs <runs> \
  --out skill-evals/<name>/benchmark.json --model <model> \
  --trigger-correct 28 --trigger-total 30 --trigger-method "live, 3 runs of 10 queries" \
  --note "anything a reader needs to judge the numbers"
```

It refuses incomplete results and runs not graded on exactly the assertions in `evals.json`, computes the summary and stores a hash of the skill, so a later edit shows the results are out of date. Report the difference honestly: a small gain is a small gain.

Delete the copies you made when you have finished.
