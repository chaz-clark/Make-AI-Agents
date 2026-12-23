# make-AGENTS-qc has moved

Checking an AGENTS.md is now part of the `make-agents-md` skill. Run its checker directly:

    python3 skills/make-agents-md/scripts/check_agents_md.py <repo>

It fails on size, missing goal cascade, missing rules, a stale skills index or placeholders, and flags procedures and history that belong elsewhere. The previous QC is in git history (`git show d3fd3f1:make-AGENTS-qc.md`). This pointer will be removed after 2027-06-30.
