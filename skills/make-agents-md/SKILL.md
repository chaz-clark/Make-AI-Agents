---
name: make-agents-md
description: Write, slim down or check a repo's AGENTS.md, the short constitution every AI coding tool reads, so it holds the goal cascade, the rules that always apply and a skills index, and stays under 24,000 bytes. Use when asked to create, update, migrate (from CLAUDE.md or a long AGENTS.md) or review an AGENTS.md. Not for writing a skill, an agent spec, a README or a single rule's wording.
license: MIT
metadata:
  owner-agent: make-ai-agents
  goal: Give every repo a short constitution that agents follow, with procedures in tested skills instead.
---

# Make an AGENTS.md

AGENTS.md is read in full by every agent in every session, so it holds only what must apply every time. Everything else lives in skills, linked files, git and the issue tracker. `knowledge/behavioral-discipline.md` applies where the repo has it, above all P-001 (read before claiming) and P-010 (respect intent).

The contract (sections, what goes where, limits) is in [references/contract.md](references/contract.md). Read it before writing.

## 1. Read the repo

Read the existing AGENTS.md, CLAUDE.md, GEMINI.md, `.cursorrules` or `.github/copilot-instructions.md`, the README, the skills folders (`skills/`, `.claude/skills/`, `.agents/skills/`) and the top-level layout. Run `scripts/check_agents_md.py <repo>` if there is an AGENTS.md.

For a review only, report what the check and your reading found, and stop. Change nothing unless asked.

Done when: you know what exists, what the check says, and what the repo is for.

## 2. Settle the goal cascade

The Project Purpose section names the goals from the user's role down to this repo's agent, and what is out of scope. Take them from the repo where it says them. Ask for the rest in one message, each with a recommended answer. Don't invent an organisation, team or goal.

Done when: every level and the out-of-scope list is stated by the repo or the user.

## 3. Sort the content

Go through every instruction you found and place it, using the contract's "What goes where" table:
- **Always applies:** keep it, in one line where you can.
- **A procedure** (steps done only for some tasks): a skill. Leave a one-line trigger in AGENTS.md. If the skill doesn't exist, say so and offer to build it with `make-skill`; don't paste the steps back in.
- **History, status, open issues:** git and the issue tracker. Drop it.
- **Detail that only some tasks need:** a linked file, with a line saying when to read it.

Keep every no-override principle and every rule about irreversible harm, whatever else moves. When unsure whether a rule always applies, keep it and say so.

Done when: every old instruction has a place, and nothing was dropped silently.

## 4. Write it

Follow the contract's section order. Point to files rather than restating them. List every skill in the repo in the `## Skills` index. Keep tool-specific instructions out, except where a tool's own setting lives (a hook file, a settings path).

Before overwriting an existing AGENTS.md, or changing any other file, show what moves where and what is dropped, and ask go / no-go. A new AGENTS.md in a repo that had none needs no go; changing the other files does.

Two companion files, each with the same go:
- **CLAUDE.md:** Claude Code reads CLAUDE.md, not AGENTS.md. Once its content has a place, replace CLAUDE.md with the one line `@AGENTS.md`, so both tools read the same rules.
- **The discipline file:** if the rules point to `knowledge/behavioral-discipline.md` and the repo lacks it, offer to copy it from Make-AI-Agents. Without it, write the gate, scope and irreversible-harm rules out in full.

Commit by the repo's own rules: a branch and a PR where it takes changes by PR, straight to its main branch where its AGENTS.md says so. With no GitHub remote, or no request to commit, leave the changes uncommitted and say so.

Done when: the file is written and the user has the summary.

## 5. Check it

Run `scripts/check_agents_md.py <repo>`. Fix every FAIL. For each FLAG, fix it or tell the user why it stays. Over 200 lines is allowed only with a reason you give the user. Then read the file once as a new agent would: could it start work, and would it know what it must never do?

Done when: the check passes and every flag is fixed or explained.
