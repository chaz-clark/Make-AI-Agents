# make-orchestrator-agent has moved

This generator is now part of the `make-agent` skill: `skills/make-agent/` (copies in `.claude/skills/` and `.agents/skills/`). Ask your AI tool to design, build, split or audit an agent and it loads the skill.

Every agent now orchestrates its skills. When and how to split into subagents is in `skills/make-agent/references/orchestration.md`; subagent file formats are in `skills/make-agent/references/subagents.md`.

What changed (#31): an agent is now an AGENTS.md plus the skills, knowledge, subagents, MCP servers and hooks it orchestrates, built only when a skill alone won't do. The Markdown-plus-JSON specs and their tiers are retired.

The previous version is in git history (`git show 001ad29:make-orchestrator-agent.md`). This pointer will be removed after 2027-06-30.
