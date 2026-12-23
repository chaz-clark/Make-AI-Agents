# Agent QC has moved

Checking an agent is now part of the `make-agent` skill (#31):

    python3 skills/make-agent/scripts/check_agent.py <repo>

It runs the AGENTS.md checks from `make-agents-md`, then checks that every skill declares the goal it serves, that subagent files for Claude Code (`.claude/agents/`) and Codex (`.codex/agents/`) are valid and agree, and that AGENTS.md names each subagent. To audit how an agent actually behaves, hold a retrospective with the `retro` skill and test its skills with `make-skill`.

The old 20-rule, 17-dimension QC guide is in git history (`git show 001ad29:README-QC.md`). Gemini Gem QC stays in `make-gems/` until that folder is removed after June 2027. This pointer will be removed after 2027-06-30.
