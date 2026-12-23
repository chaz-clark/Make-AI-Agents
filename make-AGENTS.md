# make-AGENTS has moved

This generator is now the `make-agents-md` skill: `skills/make-agents-md/` (copies in `.claude/skills/` and `.agents/skills/`). Ask your AI tool to write, slim down or check an AGENTS.md and it loads the skill.

What changed (#30): generated files follow the skills-first contract in `skills/make-agents-md/references/contract.md`. They have a goal cascade, a 24,000-byte limit and a skills index. Procedures, the learning loop, handoff rules and Active Context move to skills, git and the issue tracker. The old AGENTS-QC-001 to 012 checks are replaced by `skills/make-agents-md/scripts/check_agents_md.py`.

The previous version is in git history (`git show d3fd3f1:make-AGENTS.md`). This pointer will be removed after 2027-06-30.
