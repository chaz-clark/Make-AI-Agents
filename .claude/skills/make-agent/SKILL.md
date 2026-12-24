---
name: make-agent
description: Design and build an AI agent as an AGENTS.md constitution plus the skills, knowledge, subagents, MCP servers and hooks it orchestrates, after first checking whether a skill alone would do. Use when asked to create, plan, scope, split or audit an agent, a subagent, a multi-agent setup or an orchestrator. Not for writing one skill (make-skill), only editing an AGENTS.md (make-agents-md), or packaging (make-plugin).
license: MIT
metadata:
  owner-agent: make-ai-agents
  goal: Build agents with one bounded goal that orchestrate tested skills, so they stay reliable as they grow.
---

# Make an agent

An agent is a goal with boundaries: an AGENTS.md that every session reads, plus the skills, knowledge, subagents, MCP servers and hooks it orchestrates. Most needs don't call for a new agent at all. An agent with a goal and limits stays reliable; one that drifts into a generalist doesn't. `knowledge/behavioral-discipline.md` applies where the repo has it.

## 1. Decide whether it needs an agent

First read the repo's AGENTS.md, its skills index and its skills folders (`skills/`, `.claude/skills/`, `.agents/skills/`), and any subagents (`.claude/agents/`, `.codex/agents/`). If something already does the job, point to it and stop; if it nearly does, recommend improving it with `make-skill` rather than adding another.

Otherwise place the need with this rule, and stop at the first match:

| The need | Build |
|---|---|
| A hard boundary the user asks for, with no exceptions | a hook or CI check, plus its line in AGENTS.md (rare: anything needing judgement is a skill or a rule) |
| Connects to outside software | the vendor's MCP server, used by a skill; if there is none, a skill whose script calls its API or CLI |
| Must apply in every session | a line in an existing AGENTS.md (`make-agents-md`) |
| A procedure or reference for some tasks | a skill (`make-skill`) |
| To share with others | a plugin (`make-plugin`) |
| A new goal area, with its own scope, rules and audience | a new agent (this skill) |
| Its own context, parallel runs, independent review, restricted tools or unattended runs | a subagent of an existing agent (this skill, step 5) |

Whether a need is a hard boundary is the user's call, settled in grilling; until they ask for one, build the skill or rule and only offer the hook. If a skill or one of the others meets the need, say so, name the skill to use and stop. Don't build an agent "to be safe". When it's unclear, ask the user, with your recommendation.

Done when: the need has one place, and you've told the user which.

## 2. Settle the goal and its boundaries

Fill the goal cascade (see `make-agents-md`'s contract): the levels above the user that the repo or the user states, the user's role, and this agent's one goal, narrower than the role's. Then what is out of scope, and who the agent serves. Take what the repo says; ask for the rest in one message with recommended answers. Never invent a goal or an organisation.

Done when: every level, the out-of-scope list and the audience come from the repo or the user.

## 3. Choose its knowledge

List what the agent must know that isn't in the code: the project's context and terms, broad domain context, and the behavioral and Toyota discipline (`knowledge/behavioral-discipline.md`; offer to copy it in when the repo lacks it). Decide for each piece whether it belongs in AGENTS.md (every session), a knowledge file loaded when needed, or a skill. See [references/knowledge.md](references/knowledge.md).

Done when: each piece of knowledge has a place and a "when to read" line.

## 4. Plan its skills

List the skills the agent needs to reach its goal. For each one, say:
- **Reuse:** a skill already in the repo or a plugin.
- **Embed:** an upstream skill copied unchanged (with its licence), such as Matt Pocock's `grilling`, `to-spec`, `to-tickets`, `code-review`, `research` and `retro`.
- **Build:** a new skill, made with `make-skill` and tested.

Tie every skill to the goal it serves. **A skill that serves no goal in the cascade is scope creep: flag it to the user and recommend dropping it or moving it to the agent whose goal it serves.** Keep the plan as small as the goal allows.

Done when: the user has agreed the skill plan, and every skill names its goal.

## 5. Decide how it orchestrates

By default the agent runs its skills itself, in one context. Add more only for a reason the user can see:
- **Subagent:** only for its own context (noisy exploration), parallel runs, independent review, restricted tools or unattended runs. Try one agent with skills first; split only when that has failed or clearly will. See [references/orchestration.md](references/orchestration.md) for when to split and how subagents hand back.
- **MCP server:** to connect to outside software: the vendor's own; if there is none, a skill whose script calls the system's API or CLI.
- **Hook or CI check:** rare, only for a hard boundary the user asked for. Otherwise offer it, and don't build it.
- **Unattended or hosted runs:** see [references/hosted-agents.md](references/hosted-agents.md).

Write each subagent in the format of every tool the repo uses: [references/subagents.md](references/subagents.md).

Give every subagent you write an explicit model: by default the cheapest that fits its job. During grilling, say so and ask one question: "Keep these cheaper models, or run every agent on your main model?" If they opt out, write `model: inherit` for Claude Code and omit `model` for Codex. See [references/cost.md](references/cost.md) for model and effort choices, templates, and ways to save tokens and usage.

Done when: every subagent, MCP server and hook has its reason written down.

## 6. Build it

When the user asked for the build, creating new files needs no further go. Changing existing files (an AGENTS.md, a skill, settings) does: ask go / no-go once, naming each file and the change. Then:
- The AGENTS.md, with `make-agents-md`: the cascade, the rules that always apply, the knowledge index and a skills index that names each skill's goal.
- Each skill to build, with `make-skill` (each is tested on its own). Each one to embed, copied unchanged with its licence.
- Each subagent file, MCP entry and hook.

Commit by the repo's own rules: where its AGENTS.md says a request covers committing (as Make-AI-Agents' does), commit on a branch and open a PR; where it says nothing, or there is no GitHub remote, leave the work uncommitted and say so.

Done when: every planned file exists, or the user has the list of what's left.

## 7. Check it

Run `scripts/check_agent.py <repo>`. It runs the AGENTS.md checks, then checks that every skill declares its goal, every subagent file is valid and listed, and the Claude Code and Codex versions of each subagent agree. Fix every FAIL; fix or explain every FLAG. Then read the AGENTS.md as a new session would: could it start work, and would it know what it must never do?

To audit an agent later, run the check again and hold a retrospective with `retro` (the Kaizen step): what slowed the agent down, and which instruction, check or skill would have prevented it.

Done when: the check passes and every flag is fixed or explained.

<!-- GENERATED by scripts/generate_adapters.py from skills/make-agent/SKILL.md. Edit the canonical file and regenerate; edits here are overwritten. -->
