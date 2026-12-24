---
name: doc_refresh_workflow
deprecated: true
deprecation_note: "Replaced by the refresh-source-docs skill (#49, 2026-12-24). The full spec is in git history."
---

# doc_refresh_workflow (retired)

This spec covered chaining refresh, analysis and merge. It was replaced on 2026-12-24 (#49) by the `refresh-source-docs` skill (`skills/refresh-source-docs/SKILL.md`), which refreshes cached docs that are out of date, stages suspect copies in `source-docs/dropbox/` for the user to decide on, and reports which skills cite the changed docs. Changing a skill to match the docs is the owning skill's job (`make-skill`, `benchmark`). The full spec is in git history: `git log -- update-agents/doc-refresh-workflow.md`.
