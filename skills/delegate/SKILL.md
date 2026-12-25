---
name: delegate
description: Hand well-defined pieces of a task to a cheaper worker agent (your own subagents, or an outside agent the repo names) while you keep the planning, the review and the merge. Use when a task splits into pieces a smaller model can do (searching, reading logs, running tests, scripted edits, drafting tests or docs), or when asked to save tokens or usage, offload work or run pieces in parallel. Not for choosing the models written into a subagent's file (make-agent), or for work too small to brief.
license: MIT
metadata:
  owner-agent: make-ai-agents
  goal: Spend the strongest model only where it's needed, so the same usage covers more work (reliability first, then less upkeep).
---

# Delegate

You are the lead; a worker is any agent at least one tier below you: a top model can lead mid or small workers, a mid model a small one. The lead keeps what needs its judgement; workers do well-defined pieces, one at a time, and the lead reviews each before the next.

## 1. Split the work

List the task's pieces and mark each **keep** or **hand off**:

- **Keep:** planning, decisions the user must make, anything needing secrets or the user's approval, the final review, and committing, opening PRs and merging.
- **Hand off:** a piece with a clear done-when that a smaller model can reach: searching code, reading logs, running tests, scripted or repetitive edits, drafting tests or docs from a decided design.
- **Do it yourself** when briefing would take longer than the work: a one-line fix, a single small file. Then the task needs no worker at all; say so and do it.

Done when: every piece is marked keep, hand off (to which worker), or do yourself.

## 2. Pick the worker

Read the repo's AGENTS.md for a **Workers** line: the outside agents it uses, their models and effort, and how to start them. It's the repo's choice; use it as written, model names included.

- **No Workers line:** use only your own subagents, and give each one an explicit model and effort, the cheapest that fits the piece: a small model for searching, reading logs and running tests; a mid model for well-defined edits and drafting tests or docs. Leaving the model out runs a subagent on your own model, the most expensive one. Take effort levels from the vendor's docs for that model, and model names from the tool's current list.
- **An outside worker:** start it the way the line says. If its tool rejects the model name, check the tool's own model list, use the match and tell the user. If it can't be started here (no terminal panes, the command isn't allowed), write the briefs anyway and tell the user the command that starts the worker, or use your own subagents instead.

Done when: each hand-off piece has a named worker, model and effort.

## 3. Brief one step at a time

Write each brief to a file outside the repo (a scratch folder) and tell the worker to read it. A brief holds:

- the **files** to read and the ones it may change, and that it is **authorised** to change them: workers often stop rather than edit files they weren't told they may;
- the **goal**, the **done-when**, and the **report**: what to say and how short (under 150 words);
- what is **off limits**: committing, pushing, other repos;
- every piece of **context** it needs, pasted in, not linked: issue text, decisions, field names. Sandboxed workers often have no network.

One step per brief. A small model may decline a long multi-step brief outright, and its mistakes compound across steps. Send the next step only after reviewing this one.

Done when: the brief file exists with all of the above, for one step.

## 4. Review each piece

The worker's report is a claim, not proof. Read the diff yourself, and run the tests yourself when the worker couldn't (sandboxes often block package managers). Check what it took from memory against the source: model names, config fields, tool names. Fix small problems yourself; send a larger one back as the next brief, naming the exact problem.

Done when: you would accept the piece if you had written it.

## 5. Finish

You commit, open the PR and merge by the repo's rules, and say in the PR which pieces a worker built and what you corrected. Close the workers you started, never ones you didn't. Report to the user: which pieces went to which worker, what you corrected, and what's left.
