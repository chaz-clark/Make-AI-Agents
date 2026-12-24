---
name: doc_refresh_agent
deprecated: true
deprecation_note: "Replaced by the refresh-source-docs skill (#49, 2026-12-24). The full spec is in git history."
---

# doc_refresh_agent (retired)

This spec covered refetching stale cached docs and updating their headers and the refresh log. It was replaced on 2026-12-24 (#49) by the `refresh-source-docs` skill (`skills/refresh-source-docs/SKILL.md`), which refreshes cached docs that are out of date, stages suspect copies in `source-docs/dropbox/` for the user to decide on, and reports which skills cite the changed docs. Changing a skill to match the docs is the owning skill's job (`make-skill`, `benchmark`). The full spec is in git history: `git log -- update-agents/doc-refresh-agent.md`.

Adding a page (`add-source-doc`) keeps this count current: 104 cached platform docs.
