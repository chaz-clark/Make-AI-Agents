---
name: add-source-doc
description: Add a vendor's documentation page to this repo's cached docs (source-docs/), with its metadata header, index entry and refresh-log entry. Use when asked to cache, track or start pulling a doc page, or when a new platform, tool or feature should join the docs this repo keeps. Not for refreshing pages already cached.
license: MIT
metadata:
  owner-agent: make-ai-agents
  goal: Keep the cached platform docs complete and current, so the generators are built from vendors' own documentation.
---

# Add a source doc

Every page in `source-docs/` carries a metadata header and appears in `knowledge/source-docs-index.md` and `source-docs/_refresh_log.json`, and the doc count appears in the index and `update-agents/doc-refresh-agent.md`. A page that skips any of them is invisible to the analysis agents, so add pages only through the bundled script, which updates them all together.

## Steps

1. **Check it isn't cached.** Search the index for the page's URL and topic. If it's there, stop: refreshing is a different job (`update-agents/doc-refresh-agent.md`).
   Done when: you know the page is new.

2. **Find the vendor's own Markdown version.** Look in the site's `llms.txt` for the page; many sites serve Markdown at `<page>.md` or when asked for `text/markdown`. Prefer it to the HTML page: HTML conversion loses code blocks and tables. Use the primary source, never a third-party write-up of it.
   Done when: you have the page's canonical URL.

3. **Name it.** `<platform>_<topic>`, lowercase with underscores, e.g. `vscode_agent_skills`. Use a platform heading already in the index (`Anthropic`, `Google ADK`, `Google Gemini`, `OpenAI`, `xAI`, `Microsoft/GitHub`, `Amazon`, `Nous Research`, `Open standards`). A company that was bought files under its new owner: Cursor is now Grok Build, under `xAI`.
   Done when: you have a name, platform and 3-8 topic keywords.

4. **Dry-run the script** from the repo root:
   ```
   uv run skills/add-source-doc/scripts/add_source_doc.py --name <name> --platform "<platform>" \
     --url <url> --keywords "<keywords>" --dry-run
   ```
   It reports the size and anything that looks wrong: a short page, a redirect stub, or a placeholder for a web component.
   Done when: the dry run reports nothing wrong. If it does, see **When the page looks wrong**.

5. **Run it for real**: the same command without `--dry-run`. Add `--notes "..."` for anything a later refresh must know, such as a moved page or why `--html` was needed.
   Done when: it prints the new total.

6. **Check the result.** Open the new file and confirm the body is the page's real content, not navigation or an error page. Run `uv run scripts/check.py`.
   Done when: the content is right and the check passes.

7. **Commit it, if the repo is on GitHub.** Check with `git remote -v`. If `origin` is a GitHub repo and the user hasn't said otherwise, commit the four changed files together (the new file, the index, the log and `update-agents/doc-refresh-agent.md`) on a new branch, never on `main`. Say what was added and why, and note "Cascade: none" (consumer repos don't read `source-docs/`). Push, open a PR, and merge it once the required checks pass. If there is no GitHub remote, or the user said not to commit, don't commit: list the changed files and stop.
   Done when: the PR is merged, or the user has the list of changed files.

## When the page looks wrong

- **Redirect stub**: the page moved. Follow it, use the new URL, and say so in `--notes`.
- **Placeholder for a web component** (a line such as `<CompatibleClients />`): the Markdown version leaves out content that a script renders. Retry with `--html`.
- **Short page**: check it isn't a stub or an error page. If it really is short, pass `--force` and say why in `--notes`.
- **Fetch error** (404, 403): the URL is wrong or the site blocks automated fetches. Find the current URL; don't use a secondary source instead.

This repo's behavioral discipline applies (`knowledge/behavioral-discipline.md`): P-001 means reading the fetched page before claiming it's right.
