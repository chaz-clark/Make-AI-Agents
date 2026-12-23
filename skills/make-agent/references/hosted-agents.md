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
| Claude Managed Agents | `source-docs/anthropic_managed_agents_overview.md`, `_quickstart.md`, `_tools.md`, `_multi_agent.md` |
| Claude Agent SDK | `source-docs/anthropic_agent_sdk.md` |
| Google managed agents, Antigravity, Deep Research | `source-docs/google_managed_agents.md`, `google_antigravity_agent.md`, `google_deep_research_agent.md` |
| OpenAI Agents SDK and sandbox agents | `source-docs/openai_agents_sdk.md`, `openai_sandbox_agents.md`, `openai_sandbox_guide.md` |

## What doesn't change

A hosted agent is still a goal with boundaries. Give it the same constitution (as its system prompt or instructions file), the same skills where the platform loads them, and the same discipline. Two things matter more without a person watching:
- **The go / no-go gate becomes a rule of what it may do alone.** Anything hard to undo or visible to others is either forbidden, or done through a reviewed step such as a PR.
- **It must stop and report on a defect**, not retry blindly: set turn, time and cost limits, and say where its report goes.

Test it in a sandbox with real inputs before scheduling it.
