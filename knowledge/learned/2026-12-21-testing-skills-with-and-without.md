---
name: What testing a skill with and without it teaches
observed_in: tickets #25 and #27, building add-source-doc and make-skill
confidence: high
---

# Lesson: the test setup needs as much checking as the skill

**Trigger:** testing a skill against a baseline, or writing the grader for one.

- **Git worktrees aren't isolated.** They share the real repo's config, hooks and branches. Baseline agents building git hooks worked in worktrees; nothing leaked, but only by luck. Use standalone copies with their own `git init`.
- **Answers leak.** The old skill sat in git history, and the new skill's `evals/` listed the expected results. Check both before the first run.
- **Capable agents already pick the right form.** Asked for a skill that should have been a hook, rule or MCP server, all nine baselines avoided building a skill. What they got wrong was acting first: all nine changed the constitution, hooks, CI or tool config without asking. Test what a skill stops an agent doing, not only what it produces. The exception was a subagent request: all three baselines built a skill wrapped around a read-only subagent, which works in Claude Code only.
- **A results recorder must compare against the test cases.** Ours checked that runs agreed with each other, so skipping the same assertion everywhere still recorded "9 of 9". An independent review found it; the author and the unit tests didn't.

**Suggested rule:** before trusting a score, ask how a broken setup could have produced the same number. The working steps are in `skills/make-skill/references/testing.md`.
