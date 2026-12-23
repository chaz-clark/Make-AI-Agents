# Hosted and unattended agents

Use a hosted (managed) agent or an SDK agent when the agent must run without a person at the keyboard: on a schedule, from CI, behind an app, or for hours at a time. A coding tool's subagent is enough for anything a person starts and watches.

## Hosted or self-run

| Choose a hosted agent when | Run it yourself (SDK) when |
|---|---|
| it runs long, with many tool calls | it is a short request and response |
| it needs a sandbox for code, files or browsing | it needs only APIs, or private systems the platform can't reach |
| state must persist across sessions | you need full control, on-prem or air-gapped |
| you want scheduling without building a loop | volume makes direct API calls cheaper |

## Platforms

Read the cached doc before designing; these change often.

| Platform | Docs |
|---|---|
| Claude Managed Agents | [overview](https://platform.claude.com/docs/en/managed-agents/overview), [quickstart](https://platform.claude.com/docs/en/managed-agents/quickstart), [tools](https://platform.claude.com/docs/en/managed-agents/tools), [multi-agent](https://platform.claude.com/docs/en/managed-agents/multiagent-orchestration) |
| Claude Agent SDK | [overview](https://code.claude.com/docs/en/agent-sdk/overview) |
| Google managed agents, Antigravity, Deep Research | [custom agents](https://aistudio.google.com/docs/custom-agents), [Antigravity agent](https://aistudio.google.com/docs/antigravity-agent), [Deep Research](https://aistudio.google.com/docs/deep-research) |
| OpenAI Agents SDK and sandbox agents | [SDK](https://openai.github.io/openai-agents-python/), [sandbox agents](https://openai.github.io/openai-agents-python/sandbox_agents/), [sandbox guide](https://openai.github.io/openai-agents-python/sandbox/guide/) |

Make-AI-Agents caches each page in `source-docs/`.

## What doesn't change

A hosted agent is still a goal with boundaries. Give it the same constitution (as its system prompt or instructions file), the same skills where the platform loads them, and the same discipline. Two things matter more without a person watching:
- **The go / no-go gate becomes a rule of what it may do alone.** Anything hard to undo or visible to others is either forbidden, or done through a reviewed step such as a PR.
- **It must stop and report on a defect**, not retry blindly: set turn, time and cost limits, and say where its report goes.

Before it runs unattended:
- **Run it interactively first**, on real inputs, until its output is right; then schedule it.
- **Name an alert channel** where its reports and failures go, and who reads them.
- **Mount only what it needs**: the files, repos and credentials for its job, nothing broader.
- **Know the platform's state model**: what persists between runs (sessions, previous interaction IDs, snapshots) and what doesn't.
- **Estimate the cost** of one run and of a month of runs, and test its sandbox limits (time, memory, network) with a realistic job.
