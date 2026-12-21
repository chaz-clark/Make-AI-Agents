# Proposal: skills-first generators

Status: superseded. A grilling session on 2026-12-20 changed several of these points; the spec issue it produced is the current plan. Kept as the starting point.
Evidence: [`docs/research/2026-12-20-skills-first-architecture.md`](../research/2026-12-20-skills-first-architecture.md).

## Recommendation

Make **a small AGENTS.md plus a set of skills** the default output of this repo. Generate a separate agent only when the job needs something a skill cannot give.

| Put it in | When it is |
| - | - |
| AGENTS.md | A fact or rule needed in every session, that the agent could not find by looking |
| Skill | A procedure, or reference needed only for some tasks |
| Hook | A rule that must hold every time |
| MCP server | A connection to an outside system |
| Subagent | Work needing its own context, parallel runs, independent review or restricted tools |
| Plugin | A set of the above shared by many repos |

Two limits on "put it all in a skill":

- A skill may not trigger. The no-override principles must therefore stay in AGENTS.md.
- `allowed-tools` pre-approves tools; it does not restrict them. An agent whose safety depends on a tool limit needs a subagent, permissions or a hook.

## 1. This repo's AGENTS.md: from 295 lines to under 150

| Section | Change |
| - | - |
| Project Purpose | Keep, shortened. Add the table above as the repo's rule for new work |
| Structure | Cut to the few non-obvious facts. It lists deleted `.json` files and "34 cached platform docs" (now 82) |
| Working Style | Keep the rules. State the no-override principles in one line each. Fix the count: the discipline file now has 11 principles, 5 of them no-override |
| Handoff document recognition | Move the seven rules to a `handling-handoffs` skill; keep one line naming the file patterns |
| Toyota Quality Loop | Remove: it repeats P-011 in the discipline file. Keep a one-line pointer |
| Learning loop | Move to a `recording-lessons` skill; keep a one-line trigger |
| Active Context | Remove the shipped history, which git already holds. Keep the push-policy table, which is a live rule |
| Existing Tooling | Replace with the skill list, once the generators are skills |
| Domain Terms | Keep only terms an agent would misread; move QC ID ranges next to the checks |

## 2. A skill that builds skills: `writing-skills`

Add one thin skill here, written with Matt Pocock's `writing-for-agents` as its quality standard. It should not copy either existing skill:

- `writing-for-agents` (MIT) covers how to write one well. It has no evals.
- `skill-creator` (Apache 2.0) covers building and evaluating one. It is heavy and partly tied to the `claude` CLI.

Ours adds only what they lack:

1. The placement table above, as the first step. The answer may be "not a skill".
2. The house rules: the six portable frontmatter fields by default; a name that says when to use it, because Codex hides descriptions; a body under 500 lines; our discipline pointer.
3. A finish line: at least three test prompts, run with and without the skill, checking triggering and output separately.

It points to the two upstream skills when they are installed.

## 3. The generators

| File | Change |
| - | - |
| `make-AGENTS.md` | Target under 200 lines instead of 800/1200. Make Active Context optional. Move procedures found in the source repo into skills |
| `make-AGENTS-qc.md` | Lower AGENTS-QC-010 to match. Add a check: "a multi-step procedure in AGENTS.md should be a skill" |
| `make-agent.md` | Ask "does this need to be an agent?" first, and route to `writing-skills` if not |
| `make-orchestrator-agent.md` | Same question: try one agent with skills before splitting into subagents |
| All `make-*` | Convert to real skills (`SKILL.md` in a matching folder, details in `references/`). Today none is valid under the spec |

## 4. Order of work

1. Merge the refreshed docs, the research and this proposal.
2. Build `writing-skills`.
3. Slim this repo's AGENTS.md using it.
4. **Pilot** on one generator (`make-AGENTS`) and one consumer repo. `vedit` is a good candidate: its AGENTS.md is already 80 lines and it has four project skills.
5. Compare old and new output on the same real tasks. Continue only if the new output is at least as good.
6. Convert the remaining generators, then hand off to the consumer repos.

Fix issue #21 (references to the deleted `behavioral_discipline.json`) during step 6, in each file as it is converted.

## Open decision

**Which tools do the consumer repos use?**

- Claude Code only: use `.claude/skills/`, allow hooks in skills, and share through a plugin.
- Mixed tools: keep to the six portable fields and `.agents/skills/`. Whether Claude Code reads that folder, directly or through a symlink, is untested, so test it first.

Until that is decided, build to the portable fields. They work in both cases.

## Risks

- The evidence that one agent with skills beats subagents is Anthropic's own, with little published data. That is why step 5 is a gate.
- Moving text out of AGENTS.md means it may not load when needed. The pilot should include tasks that depend on a moved rule.
