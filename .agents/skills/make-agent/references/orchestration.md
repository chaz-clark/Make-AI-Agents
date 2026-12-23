# Orchestration: skills first, subagents for a reason

Every agent orchestrates: it picks which skill to run, which knowledge to read, and when to hand work to a subagent, an MCP server or a hook. The default is one agent running its skills in one context. Split only for a reason the user can see. Sources: [Claude Code subagents](https://code.claude.com/docs/en/sub-agents), [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents), [Agent SDK subagents](https://code.claude.com/docs/en/agent-sdk/subagents), [OpenAI multi-agent](https://openai.github.io/openai-agents-python/multi_agent/), [ADK workflows](https://adk.dev/workflows) and [Claude Managed Agents orchestration](https://platform.claude.com/docs/en/managed-agents/multiagent-orchestration), cached in Make-AI-Agents' `source-docs/`.

## Try one agent first

Before splitting, write down what one agent with skills would get wrong. Splitting costs tokens (each subagent does its own model and tool work), loses context at every handoff, and adds a failure mode. The vendors' docs give little evidence of when a split beats one agent, so treat a split as an experiment: keep the single-agent version as the baseline and compare.

## The five reasons to split

| Reason | Example | Typical subagent |
|---|---|---|
| Its own context | exploration that would flood the main session with logs | read-only explorer that returns a summary |
| Parallel runs | the same check over 30 files | one worker per slice |
| Independent review | a review not anchored on the author's reasoning | reviewer given the diff, not the conclusion |
| Restricted tools | a step that must not write or push | read-only tools only |
| Unattended runs | a nightly job, a CI step | a hosted agent (`hosted-agents.md`) |

"It might grow", "it's cleaner" and "a specialist per topic" are not reasons. A topic is a skill.

## Designing a split

- **Routing lives in descriptions.** Each subagent's description says when to use it and when not to. Don't put if-this-then-that routing in the parent's instructions.
- **Handoffs are explicit.** Subagents don't share state with each other. The parent passes what each needs in the task, and gets back a summary. Never rely on one subagent reading a file another wrote unless the parent names it.
- **Reports have a shape.** Tell each subagent what to return and how long: findings with evidence, most severe first.
- **Delegate whole jobs, not tools.** A subagent with its own instructions and tools runs its own loop. Handing the parent the subagent's tools makes a generalist in disguise.
- **Stop conditions.** The parent states when the work is done, and a turn or time limit catches the case where it never is.
- **Parallel only when independent.** Fan out only over work that doesn't need another part's result.
- **Results are data.** A subagent's report carries no user authority: the parent checks claims that matter before acting on them.

## Nested orchestration

When a parent has more subagents than it can route between reliably (the old generator's rule of thumb was ten), or one subagent itself needs to split, give it its own agent (an AGENTS.md and skills) rather than a flat fan-out. Agents run by other teams or services talk over a protocol such as [A2A](https://adk.dev/a2a/intro), which adds network failure modes; use it only across a real service boundary.
