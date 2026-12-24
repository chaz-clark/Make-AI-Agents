---
name: refresh-source-docs
description: Refresh this repo's cached vendor docs (source-docs/) that are out of date, or chosen ones on request, keeping each doc's header and the refresh log right and never overwriting a good copy with a suspect fetch. Reports what changed and which skills cite the changed docs. Use when asked to refresh, update or re-pull the cached docs, check which are out of date, or run the monthly doc refresh. Not for adding a page that isn't cached yet (add-source-doc), reading or summarising a doc, or changing skills to match the docs.
license: MIT
metadata:
  owner-agent: make-ai-agents
  goal: Keep the cached platform docs complete and current, so the generators are built from vendors' own documentation.
---

# Refresh source docs

Each page in `source-docs/` has a header (`source_url`, `last_fetched`, `notes`) and an entry in `source-docs/_refresh_log.json` recording the last refresh attempt. The bundled script does the refresh and keeps both right; this skill decides what to refresh and what to tell the user.

## Steps

1. **See what's due.** The script is `scripts/refresh_source_docs.py` in this skill's folder (`skills/refresh-source-docs/` in this repo). From the repo root:
   ```
   uv run <skill folder>/scripts/refresh_source_docs.py --list
   ```
   A doc is due when its last attempt is over 30 days old or failed. To narrow or force it, add `--platform "<platform>"` (an index heading such as `xAI`), `--all`, or `--name <doc>` for chosen docs (due or not). A page that isn't cached at all goes to `add-source-doc`.
   Done when: you know which docs are due. If none are, stop and tell the user, with the options for refreshing anyway.

2. **Refresh them**: the same command without `--list`. For each doc it reports `updated`, `unchanged`, `staged` or `failed`, and the skills that cite each changed doc.
   Done when: the report is printed.

3. **Read what changed.** Open each updated doc and confirm the body is the page's real content, not navigation or an error page (P-001 in `knowledge/behavioral-discipline.md`: read before claiming). A doc that now looks wrong: put the old copy back with `--undo <doc> --reason "<what's wrong>"`, which also logs the refresh as failed so it is due again, and report it.
   Done when: every updated doc has been read.

4. **Handle what wasn't written.**
   - **Staged** (`source-docs/dropbox/<doc>.md`): the new copy looked wrong or was under half the cached size, so the cached copy was kept. Pages do shrink legitimately; compare the two and tell the user which you think is right. Replacing the cached copy is their call.
   - **Failed**: say why (from the report). If the page moved or the site blocks automated fetches, see `add-source-doc`'s *When the page looks wrong*; `update-agents/fetch_doc.py --help` covers the browser and manual-save fallbacks.
   Done when: each staged or failed doc has a recommendation.

5. **Run the check**: `uv run scripts/check.py`.
   Done when: it passes.

6. **Commit, if the repo is on GitHub.** Check with `git remote -v`. If `origin` is a GitHub repo and the user hasn't said otherwise, commit the refreshed docs and the log (and the index, if a URL moved) on a new branch, never on `main`, with "Cascade: none" (consumer repos don't read `source-docs/`). Push, open one PR for the whole refresh, and merge it once the required checks pass. Staged pages stay out: `source-docs/dropbox/` is git-ignored. Otherwise don't commit: list the changed files.
   Done when: the PR is merged, or the user has the list.

## Report

End with: what was refreshed (updated, unchanged, staged, failed), and for each updated or staged doc, the skills that cite it, so the user can decide whether a skill needs changing. Changing a skill to match is a separate job: `make-skill` to improve it, `benchmark` to measure it.
