# Writing subagents

A subagent runs in its own context with its own instructions, and hands a summary back to the agent that started it. Write one only for a reason from step 5. Sources: [Claude Code subagents](https://code.claude.com/docs/en/sub-agents) and [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents); in Make-AI-Agents they are cached as `source-docs/claude_code_subagents.md` and `source-docs/openai_codex_subagents.md`.

Set model and effort on purpose; leaving them out inherits the main session's model.

## Good subagents

- **One narrow job**, stated in the description as when to use it ("Use to review a diff for correctness; not for writing code").
- **Only the tools that job needs.** In Claude Code a reviewer or explorer gets no Write or Edit. Codex can't narrow a custom agent's sandbox (see below), so there "read-only" holds only through the instructions, unless the parent session runs read-only.
- **Few tools, well described.** Past 10 to 20 tools, or with thin tool descriptions, agents pick the wrong one. The same goes for MCP servers: add one only when a skill needs it.
- **Instructions that stop drift**: what to do, what not to touch, and the shape of the report it hands back.
- **The same name in every tool**, so the AGENTS.md can name it once.

## Claude Code: `.claude/agents/<name>.md`

```markdown
---
name: diff-reviewer
description: Use to review a diff for correctness bugs before a PR. Not for writing or fixing code.
tools: Read, Grep, Glob, Bash
skills:
  - code-review
---

You review diffs. Read the diff and the code around it; report real bugs, most severe first,
each with file:line and a failing case. Change no files. Keep the report under 500 words.
```

Required: `name`, `description`. Optional: `tools` (comma-separated or a list; omit to inherit all), `disallowedTools`, `model`, `permissionMode`, `skills` (preloaded in full), `mcpServers`, `hooks`, `memory`. The body is the subagent's system prompt. Project scope `.claude/agents/`; personal `~/.claude/agents/`.

## Codex: `.codex/agents/<name>.toml`

```toml
name = "diff-reviewer"
description = "Use to review a diff for correctness bugs before a PR. Not for writing or fixing code."
developer_instructions = """
You review diffs. Read the diff and the code around it; report real bugs, most severe first,
each with file:line and a failing case. Change no files. Keep the report under 500 words.
"""
```

Required: `name`, `description`, `developer_instructions`. Optional: `model`, `model_reasoning_effort`, `features.*` set to `false` to remove capabilities (`features.shell_tool`, `features.apps`, `features.plugins`), `skills.config` to disable skills. A custom agent can't change the sandbox, approvals or MCP servers: it inherits the parent's. Project scope `.codex/agents/`; personal `~/.codex/agents/`.

## Keeping the two in step

Use the same `name` and `description`, and the same instructions in the Markdown body and `developer_instructions`. The checker compares them. Restrict tools in each tool's own way: `tools` or `disallowedTools` in Claude Code; in Codex, `features.*` removes whole capabilities (the shell, apps, plugins) but can't make file access read-only, because the sandbox comes from the parent session.

## When a write is blocked

`.claude/` is a protected path in Claude Code: a write there asks first in the default and `acceptEdits` modes, allow rules don't pre-approve it, and a non-interactive run (`claude -p`) in the default mode denies it (source-docs/claude_code_permission_modes.md, "Protected paths"). When a write is blocked, show the whole file, frontmatter and body, with its path, so the user can approve the write or paste it in. Don't move the instructions to another file to get round the block: the two tools' files should each be complete.

## Other tools

Gemini CLI, Antigravity, Copilot and Grok have their own agent formats; check `source-docs/` for the current one before writing for them, and cache the page with `add-source-doc` if it's missing.
