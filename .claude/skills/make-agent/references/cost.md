# Choosing subagent models

Choose a model and effort that fit the job. Keep planning and final review in the main session.

| Work | Model | Effort |
|---|---|---|
| Search, reading, and running tests | Haiku | low |
| Well-defined edits and reviews | Sonnet | medium |
| Planning and final review | Main session's model | Main session's effort |

In Codex the cheap model is `gpt-6-luna`, and OpenAI's advice is to start it at `high` effort; `gpt-6.2-sol` suits everyday agents. A Codex custom agent can't be made read-only (it inherits the parent's sandbox and approvals), and turning off its shell (`features.shell_tool = false`) leaves a scout no way to search, so its instructions carry the read-only rule.

Run two or three agents at once only when their work is truly separate. Give each a tight brief with the files to use, the goal, what counts as done, and the report length. Share only the context needed for that job: name the files instead of letting each agent explore, and end an agent once it has reported rather than leaving it to wait.

## Copy-only templates

These examples are for copying and adapting. They are not installed by default.

### Scout

Claude Code file `.claude/agents/scout.md`:

```markdown
---
name: scout
description: Find relevant code and report where it lives. Use for focused repository searches.
tools: Read, Grep, Glob, Bash
disallowedTools: Write, Edit, NotebookEdit
model: haiku
effort: low
---
Find code relevant to the files and goal in the task. Read only. Report the most useful paths and symbols with brief evidence. Keep the report under 200 words.
```

Codex file `.codex/agents/scout.toml`:

```toml
name = "scout"
description = "Find relevant code and report where it lives. Use for focused repository searches."
model = "gpt-6-luna"
model_reasoning_effort = "high"
developer_instructions = """
Find code relevant to the files and goal in the task. Read only. Report the most useful paths and symbols with brief evidence. Keep the report under 200 words.
"""
```

### Reviewer

Claude Code file `.claude/agents/reviewer.md`:

```markdown
---
name: reviewer
description: Review a proposed change for concrete correctness problems. Use after edits are complete.
tools: Read, Grep, Glob, Bash
model: sonnet
effort: medium
---
Review the specified changes for concrete bugs and missing coverage. Do not edit files. Report findings with file and line, or say no findings. Keep the report under 200 words.
```

Codex file `.codex/agents/reviewer.toml`:

```toml
name = "reviewer"
description = "Review a proposed change for concrete correctness problems. Use after edits are complete."
model = "gpt-6.2-sol"
model_reasoning_effort = "medium"
developer_instructions = """
Review the specified changes for concrete bugs and missing coverage. Do not edit files. Report findings with file and line, or say no findings. Keep the report under 200 words.
"""
```
