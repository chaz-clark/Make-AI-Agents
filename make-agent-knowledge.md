# make-agent-knowledge has moved

This generator is now part of the `make-agent` skill: `skills/make-agent/` (copies in `.claude/skills/` and `.agents/skills/`). Ask your AI tool to design, build, split or audit an agent and it loads the skill.

Choosing and placing an agent's knowledge is step 3 of the skill; the three shapes (reference, identity, procedural) are in `skills/make-agent/references/knowledge.md`.

What changed (#31): an agent is now an AGENTS.md plus the skills, knowledge, subagents, MCP servers and hooks it orchestrates, built only when a skill alone won't do. The Markdown-plus-JSON specs and their tiers are retired.

The previous version is in git history (`git show 001ad29:make-agent-knowledge.md`). This pointer will be removed after 2027-06-30.
