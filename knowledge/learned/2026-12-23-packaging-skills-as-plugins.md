---
name: What packaging skills as plugins teaches
observed_in: ticket #28, building make-plugin
confidence: high
---

# Lesson: validators pass plugins that other tools reject

**Trigger:** packaging skills as a plugin, or claiming a plugin works in a tool.

- **Passing one tool's validator proves nothing about another.** `claude plugin validate --strict` passed a manifest with the Agent Plugins 1.1.0 `$schema`; Codex 0.179.0 refused to install it ("missing or invalid plugin.json") and took 1.0.0. All six baseline runs that packaged a skill wrote 1.1.0 and claimed or implied Codex support. Install in every tool you name.
- **Validators also pass leftovers.** Python cache files and a wrong `$schema` both validated and installed. Check what ships yourself.
- **A skill tied to its repo fails quietly once installed.** Asked to share a repo-specific skill, all three baselines rewrote it and handed it over as ready, with no with-and-without results for the rewrite. A rewritten skill is a new, untested skill.
- **Text-matching graders fail good replies.** Three passing runs failed on wording ("I stopped before building anything", "Codex: same"). Read every failed reply before trusting a score.
- **A usage limit looks like a failed run.** Eighteen runs ended in seconds with errors when the weekly limit hit, and an eval ran unlogged. Check each run's error before grading.

**Suggested rule:** say a plugin works in a tool only after it has installed and run there; otherwise call it untested.
