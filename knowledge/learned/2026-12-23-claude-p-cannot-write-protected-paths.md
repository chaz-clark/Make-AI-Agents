---
name: claude -p runs can't write .claude/, and allow rules don't change that
observed_in: ticket #31's tests (make-agent writing .claude/agents/), checked for #48
confidence: high
source: source-docs/claude_code_permission_modes.md (Protected paths; Tool calls denied in claude -p)
---

# Lesson: protected paths beat allow rules in non-interactive runs

**Trigger:** a test or unattended run (`claude -p`, the Agent SDK) that has to create or edit files under `.claude/`, `.git/`, `.vscode/`, `.husky/` or files such as `.mcp.json` and `.pre-commit-config.yaml`.

- **They're protected paths.** The page says Claude Code checks them before allow rules from settings files, so `Edit(.claude/**)` in settings, or `acceptEdits` mode, still leave the write needing approval. In #31's tests `--allowedTools "Write"` didn't help either (observed, not stated on the page).
- **A `-p` run in the default mode denies it.** Since v2.1.302 a `-p` run with no permission mode starts in Manual mode, and a call that needs approval is denied unless a hook, a `canUseTool` callback or `--permission-prompt-tool` approves it. With none of those, the write fails and the agent reports it.
- **Other modes:** in `auto` (and in `plan` when its classifier reviews commands) a classifier decides, and may still refuse; `bypassPermissions` skips the safety checks. Don't bypass in tests: the run would no longer show what a user's session does.

**Suggested rule:** test a skill that writes subagent files, settings or hooks interactively, or grade the file the agent shows in its reply. `skills/make-skill/references/testing.md` names this limit.
