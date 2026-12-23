# Writing subagents

A subagent runs in its own context with its own instructions, and hands a summary back to the agent that started it. Write one only for a reason from step 5. Sources: `source-docs/claude_code_subagents.md`, `source-docs/openai_codex_subagents.md`.

## Good subagents

- **One narrow job**, stated in the description as when to use it ("Use to review a diff for correctness; not for writing code").
- **Only the tools that job needs.** A reviewer or explorer gets read-only tools.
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

Use the same `name` and `description`, and the same instructions in the Markdown body and `developer_instructions`. The checker compares them. Restrict tools in each tool's own way: `tools` in Claude Code, `features.*` in Codex.

## When a write is blocked

Claude Code asks before any write under `.claude/`, so a non-interactive run can't create `.claude/agents/<name>.md`. Then show the whole file, frontmatter and body, with its path, so the user can approve the write or paste it in. Don't move the instructions to another file to get round the block: the two tools' files should each be complete.

## Other tools

Gemini CLI, Antigravity, Copilot and Grok have their own agent formats; check `source-docs/` for the current one before writing for them, and cache the page with `add-source-doc` if it's missing.
