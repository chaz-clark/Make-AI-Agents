---
name: make-skill
description: Build, rebuild or improve an agent skill, tested with and without it before it counts as done. Use when asked to make a skill, to turn a procedure, prompt, checklist or repeated correction into something agents do on their own, to set something up so agents stop forgetting a step, or to decide whether a need should be a skill at all or a rule, hook, MCP server, subagent or plugin. Not for packaging finished skills as a plugin, using or explaining a skill that exists, or editing a constitution or other docs.
license: MIT
metadata:
  owner-agent: make-ai-agents
  goal: Give every agent small, tested skills for its procedures, so its constitution stays short and its work stays reliable.
---

# Make a skill

A skill is finished when tests show it helps, not when it is written. Work the steps in order. "The repo" is the one the skill will live in. If it has `knowledge/behavioral-discipline.md`, that applies throughout, above all P-001 (read before claiming), P-003 (stop on defect) and P-010 (respect intent).

## 1. Place the need

Decide what the need is before building anything. A skill is the default: most needs are procedures or reference an agent uses with judgement.

| The need | Build |
|---|---|
| A fact or rule wanted in every session | A line in the constitution (`AGENTS.md` or `CLAUDE.md`) |
| A hard boundary the user wants enforced with no exceptions ("never", "can't be skipped", "block") | A hook, git hook or CI check: code runs where instructions can be missed. Hooks are rare; anything that needs judgement or allows exceptions is a skill or a rule |
| Connecting to outside software: live access to a system or its data | An MCP server: look for the vendor's official one first. If there is none but the system has an API (or a CLI), a skill whose script calls it |
| Work needing its own context, parallel runs, independent review, restricted tools or unattended runs | A subagent: build it with the `make-agent` skill if the repo has one |
| Sharing finished skills | Between your own repos, copy the skill folders. For one-command installs and updates for anyone, a plugin: build it with the `make-plugin` skill if the repo has one |
| A procedure, or reference used only in some sessions | A skill: continue |

Whether a need is a hard boundary is the user's call: when you question them with `grilling` (step 3), ask it there and write the answer into the spec. Until they ask for a hard restriction, build the skill or rule and mention a hook or CI check only as an option, never as part of the plan you recommend.

If it isn't a skill, stop: name the right form, say why in a sentence or two, draft it or offer to, and create no skill. Hook, MCP, subagent and plugin formats differ by tool and change often, so before you name any command, file or format for one, or draft it, load the skill the table names for it, or read that tool's current docs: the repo's cached copy (`source-docs/` in Make-AI-Agents) if there is one, otherwise the official page. Get the user's go before changing a constitution, hook or CI. If only part of the need is a skill, say which part and build that part.

Rules about irreversible harm, and an agent's unconditional rules, always stay in the constitution, whatever else is built.

Done when: you have named the form and the reason.

## 2. Name the owner and the goal

Every skill belongs to one agent and serves one of its goals. Read the repo's constitution for the agent's purpose and scope. State the owner, the goal, and what the skill will not do. If the skill falls outside the agent's scope, say so and ask before building. If the repo has no constitution, or it states no purpose, ask the user who owns the skill and what goal it serves.

Done when: owner, goal and limits are each one line.

## 3. Settle the design

Read an existing skill in the repo and follow its conventions. Do the task once by hand, or read a real example of it, so the skill records what actually happens. Look for a skill or script that already does the job.

If decisions remain that only the user can make, question them with the `grilling` skill. For a build of several sessions, write a spec with `to-spec` and split it with `to-tickets`. Without those skills, ask your numbered questions in one message, each with a recommended answer.

Done when: nothing about scope, inputs or output is assumed silently.

## 4. Write the tests

Before the skill's body, write `evals/evals.json` with at least three realistic prompts, each with an expected output and checkable assertions. Include a case where the right move is to do nothing or to refuse. Put about ten trigger queries in `evals/trigger_queries.json`: half that should load the skill, half near misses that should not. Formats and advice: [references/testing.md](references/testing.md).

Done when: someone else could grade a run from the assertions alone.

## 5. Build it

Write `skills/<name>/SKILL.md` in the repo's canonical skills folder. If the repo has no such folder, use `.agents/skills/` for most tools and `.claude/skills/` for Claude Code. If it serves both, keep the original in `skills/` and copy it to both.

**House rules**
- **Name:** matches the folder; at most 64 lowercase letters, digits and single hyphens. It says when to use the skill (`write-release-notes`, not `release-helper`), because Codex can hide descriptions and show only names.
- **Frontmatter:** only `name`, `description`, `license`, `compatibility`, `metadata` and `allowed-tools`. A Claude Code-only field needs `compatibility` to say the skill needs Claude Code.
- **Description:** at most 1,024 characters. What it does, then "Use when...", then the near misses it isn't for.
- **Owner:** `metadata.owner-agent` and `metadata.goal`, as quoted or plain strings.
- **Size:** under 500 lines. Move detail that only some runs need to `references/`, and say in `SKILL.md` when to read it.
- **Scripts:** put mechanical work in `scripts/`. A script fails with a clear message and changes nothing when its input is wrong.
- **Discipline:** if the repo has a behavioral discipline file, point to it by path and name the rules that matter most here. Don't copy it.

**Writing checklist** (`writing-for-agents` has the full version; use it when installed)
- Every step ends with a check that tells done from not done.
- Say what to do. Keep "never" for hard limits, paired with what to do instead.
- Each fact lives in one place. Point to files and `--help` output rather than restating them.
- Cut any sentence that wouldn't change what a capable agent does anyway.
- Anything hard to undo or visible to others (commit, push, publish, send, delete) is conditional on the user wanting it.

Anthropic's or Codex's `skill-creator`, when installed, can help draft and tune descriptions. These house rules still apply.

Then add the skill to the owning agent's index, the `## Skills` table in its constitution. If there is no table or no constitution, show the user the one you would add (skill, when to use it) and add it on their go. Regenerate any generated copies, and run the repo's check script. Without a check script, go through the house rules above one by one against the finished files.

Done when: the index lists the skill and the check fails on nothing except missing test results.

## 6. Review before testing

The with and without runs are the expensive part, and any change to the skill afterwards means running them all again, so find the faults first. If the skill ships a script, write its unit tests and run them, covering the edge cases in [references/testing.md](references/testing.md) (*Scripts*), not just the input you built it for. Then review the skill and its scripts with `code-review` against the request and the repo's standards. Without that skill, reread the diff once for each.

Done when: the script tests pass and every review finding is fixed or explained.

## 7. Test with and without the skill

Follow [references/testing.md](references/testing.md): at least three prompts, three runs each with the skill and three without, each run in its own repo. `scripts/run_evals.py` builds the repos and runs both sides; keep the cases' fixture and grader in the skill's `evals/` folder. Test triggering separately. Record the results with `scripts/record_results.py`.

Read the runs themselves as well as the scores, and the doubtful results on both sides before hand-grading any. Fix what they show; if that changes the skill, review the change and rerun: a changed skill needs fresh results. If the skill doesn't beat the baseline on quality, cost or consistency, tell the user and recommend dropping it.

The runs take a while; wait for them. Before you reply, every test run you started has finished and its results are read, because nothing may come back to you after the reply (in `claude -p`, a scheduled or a CI run, nothing does). A background task, a scheduled wake-up or a reply saying you'll record the results later is not waiting. If a shell command here has a time limit shorter than the runs, start them in the background and then wait in the foreground: repeat a short command that waits and checks their output (for example `sleep 240; tail -3 <its log>`) until the runner prints its last line (`done:` for test runs, `triggers:` for trigger runs). If one can't finish here, stop it and treat the skill as a draft (below).

If you can't run the tests here, for example because you can't start separate agent runs, the skill is a **draft**. Say so, and give the user the exact step that remains. Never record results from runs that didn't happen.

Done when: `benchmark.json` holds real results for the skill's current version and the repo's check passes.

## 8. Keep the lesson

If the work showed something surprising and reusable, write it to the repo's learned-knowledge folder (`knowledge/learned/YYYY-MM-DD-<slug>.md` where one exists), in the format of the files there. Without such a folder, put the lesson in your final message. No lesson, no file.

Done when: the lesson is saved, or you can say why there was none.

Finish by telling the user: what was built, its owner and goal, the with and without results, what wasn't tested, and anything they need to do.

<!-- GENERATED by scripts/generate_adapters.py from skills/make-skill/SKILL.md. Edit the canonical file and regenerate; edits here are overwritten. -->
