---
name: merge_agent
deprecated: true
deprecation_note: "Replaced by the refresh-source-docs skill (#49, 2026-12-24). The full spec is in git history."
---

# merge_agent (retired)

This spec covered merging staged pages from source-docs/dropbox/ into the cache. It was replaced on 2026-12-24 (#49) by the `refresh-source-docs` skill (`skills/refresh-source-docs/SKILL.md`), which refreshes cached docs that are out of date, stages suspect copies in `source-docs/dropbox/` for the user to decide on, and reports which skills cite the changed docs. Changing a skill to match the docs is the owning skill's job (`make-skill`, `benchmark`). The full spec is in git history: `git log -- update-agents/merge-agent.md`.
