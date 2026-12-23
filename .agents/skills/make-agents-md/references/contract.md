# The AGENTS.md contract

## Limits

- **24,000 bytes, hard.** The lowest limit among the big tools:
  - Antigravity cuts a rule file at 24,000 bytes (its rules docs, cited in `docs/research/2026-12-20-skills-first-architecture.md`; not yet cached in `source-docs/`).
  - Codex stops adding instruction files once all of them together, the user's global file included, reach 32 KiB (`project_doc_max_bytes`, `source-docs/openai_codex_agents_md.md`). A large AGENTS.md can push out the files after it.
  - Claude Code warns at 40,000 characters per file with a 200K context (`source-docs/claude_code_memory.md`).
- **200 lines, target.** Longer needs a reason.
- **No procedures.** Five or more numbered steps belong in a skill.

## Sections, in order

| Section | Required | Holds |
|---|---|---|
| YAML frontmatter | yes | `name`, `description`; optional `version`, `author`, `license` |
| `# <Project>` | yes | the name and one line on what the repo is |
| `## Project Purpose` | yes | the goal cascade table, what this is, what is out of scope, the audience |
| `## Rules that always apply` | yes | the discipline pointer, the no-override principles by name, the go / no-go gate, scope, irreversible harm, branch and review rules, how checks run, project rules that apply every time |
| `## Skills` | when the repo has skills | `Skill | Use it to` table listing every skill; where the source lives and how copies are generated |
| `## Handoffs and lessons` | when the repo uses them | one-line triggers: a handoff file → `handle-handoff`; a surprise worth keeping → `record-lesson` |
| `## Push policy` | when the owner works across repos | repo, remote, how it takes changes |
| `## Structure` | optional | a short map of top-level folders, only where names mislead |
| `## Domain Terms` | optional | `Term | Definition` for words an agent would misread |
| `## Knowledge index` | optional | `Topic | File | When to read` for on-demand knowledge files |

Old sections and where they go: Working Style → Rules that always apply; Toyota Quality Loop → the discipline file (name P-011 in the rules); Learning loop → `record-lesson`; Handoff document recognition → `handle-handoff`; Active Context → git and the issue tracker; Existing Tooling → skills, or a short table if the tools aren't skills yet; External System Lessons → `knowledge/learned/`.

## Companion files

- **CLAUDE.md** is the single line `@AGENTS.md`. Claude Code reads CLAUDE.md and ignores AGENTS.md when CLAUDE.md exists (`source-docs/claude_code_memory.md`). The checker flags a CLAUDE.md without the import.
- **The discipline file** (`knowledge/behavioral-discipline.md`) is copied in when the rules point to it. The checker fails on a pointer to a file that isn't there.

## Goal cascade

```markdown
| Level | Goal |
|---|---|
| Organisation | <only if the user gives one> |
| Unit or group | <only if the user gives one> |
| User's role | <what the person this agent assists is responsible for> |
| This agent | <one goal, narrower than the role's> |

**Out of scope:** <what this agent must not take on, even if asked casually>
```

An agent with a goal and limits stays reliable; a generalist with many skills drifts. Every skill in the index should serve the agent's goal; one that doesn't is a sign of scope creep.

## What goes where

| Instruction | Place |
|---|---|
| Applies to every task (a rule, a limit, a principle) | AGENTS.md, one line |
| A sequence of steps for some tasks | a skill, triggered from AGENTS.md |
| Must happen or be blocked every time | a hook or CI check, named in AGENTS.md |
| Reference needed for some tasks | a linked file, with when to read it |
| What happened, what's in flight | git history and the issue tracker |
| A lesson from a surprise | `knowledge/learned/` via `record-lesson` |

## The rules every AGENTS.md keeps

- A pointer to the discipline file, when the repo has one, and the no-override principles by name: P-001 Read Before Claiming, P-003 Stop on Defect, P-007 Pull Don't Push, P-010 Respect Intent, P-011 the Toyota Quality Loop.
- The go / no-go gate before anything hard to undo or visible to others.
- Scope: anything outside the request or agreed plan needs its own go.
- Irreversible harm: no deleting user files, rewriting shared history or publishing without a go.

A repo without the discipline file still keeps the last three, in its own words.
