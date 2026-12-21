# Skills-first architecture: what primary sources support

Research date: 2026-12-20. Scope: how to divide agent capability between skills, AGENTS.md/CLAUDE.md, subagents, hooks, MCP and plugins. Findings only, no proposed edits.

Lines marked **Inference** are my reading, not a source's statement. "CC" = Claude Code. Several doc sites have moved: `claude.com/blog/*` now redirects to `claude.com/resources/articles/*`, `developers.openai.com/codex/*` to `learn.chatgpt.com/docs/*`, and `docs.x.ai` to `docs.grok.com`. URLs below are the final ones.

## Conclusions

1. **The direction is right.** Anthropic says it "stopped building specialized agents and started building skills instead" ([Jan 2026][building]). In Oct 2026 it reported that "a single agent with skills frequently outperformed" subagent designs in several enterprise comparisons ([fold][fold]).
2. **"Skills instead of agents" overstates it.** The shift is from *many specialist agents* to *one general agent plus skills*. Subagents remain recommended for isolation, parallel work, independent review and restricted permissions.
3. **The 80% figure is unsupported.** No source I read says skills have 80% of what agents have. The only 80% I found is different: Anthropic cut CC's *system prompt* "by over 80%" for advanced models ([fold][fold]). That may be where the number came from (inference).
4. **"Knowledge, tools, scripts and hooks all in a skill" is mostly true in CC and partly false elsewhere.** Knowledge and scripts are portable. Hooks in a skill are CC-only. "Tools" means bundled scripts plus permission pre-approval; a skill does not define new tools or connections.
5. **Official guidance is to split by load pattern.** Always-needed facts go in CLAUDE.md/AGENTS.md, procedures and occasional reference in skills, must-always-happen rules in hooks, external systems in MCP, isolated work in subagents, and multi-repo distribution in plugins.
6. **Size: Anthropic targets under 200 lines for CLAUDE.md and under 500 for SKILL.md.** This repo's 800/1200-line and 30/40KB AGENTS.md thresholds are far looser. They also exceed hard limits elsewhere: Antigravity truncates a rule file at 24,000 bytes and Codex stops at 32 KiB combined.
7. **CC now reads AGENTS.md natively** (v2.1.277, 2026-09-18), but by default only when no project CLAUDE.md exists.
8. **SKILL.md is portable across all four vendors; the folder is not.** `.agents/skills/` covers Codex, Gemini CLI, Antigravity and Grok's Agents Window. CC documents only `.claude/skills/`.
9. **Codex CLI now hides skill descriptions by default** (0.176.0+), so implicit triggering there depends on the skill's *name*.
10. **The two skill-building skills complement each other.** skill-creator is a build-and-evaluate workflow (Apache 2.0); `writing-for-agents` is a writing-quality reference (MIT). Both licences allow vendoring. Pocock has no separate skill-writing skill today: `write-a-skill` became `writing-great-skills`, then `writing-for-agents`.

### The owner's belief, claim by claim

| Claim | Verdict | Basis |
| - | - | - |
| Anthropic is focusing on skills rather than building specialist agents | **Supported** | [building][building], [fold][fold] |
| Skills replace agents | **Contradicted** | "subagents still have their place" ([fold][fold]); skills and subagents "solve different problems" ([features][features]) |
| Skills hold knowledge | **Supported** | [spec][spec] |
| Skills hold scripts | **Supported** | `scripts/` is in the open [spec][spec] |
| Skills hold tools | **Partly** | Scripts yes. `allowed-tools` pre-approves existing tools and does not add or restrict them ([CC skills][ccskills]) |
| Skills hold hooks | **CC only** | Not in the [spec][spec]; a CC frontmatter field ([hooks][hooks]) |
| Skills are about 80% of an agent | **Unsupported** | No source found |
| AGENTS.md should shrink in favour of skills | **Supported** | [memory][memory], [steering][steering], [Codex][codexcustom] |

## 1. What a skill can contain and do

### Frontmatter

**Open spec, six fields** ([spec][spec]): `name` (required, max 64 chars, lowercase letters/numbers/hyphens, must match the folder name), `description` (required, max 1024), `license`, `compatibility` (max 500), `metadata` (string map), `allowed-tools` (experimental; "support … may vary").

**CC extensions** ([CC skills][ccskills]): `when_to_use`, `argument-hint`, `arguments`, `disable-model-invocation`, `user-invocable`, `disallowed-tools`, `model`, `effort`, `context`, `agent`, `background`, `hooks`, `paths`, `shell`. In CC every field is optional and unknown fields are silently ignored.

**The portability trap:** claude.ai uploads, the Skills API and `package_skill.py` accept only the six spec fields. Anything else "fails with a hard error instead of ignoring the field" ([CC skills][ccskills]). Custom data belongs under `metadata`.

### Capabilities

| Capability | Where it works | Detail |
| - | - | - |
| Progressive disclosure | Everywhere | Metadata (~100 tokens), then body (<5,000 tokens recommended), then files on demand ([spec][spec]) |
| `scripts/`, `references/`, `assets/` | Everywhere | Run scripts cost only their output ([overview][overview]). Keep references one level deep ([spec][spec]) |
| Invocation control | CC, partly Grok and Codex | `disable-model-invocation` = user only, and removes the description from context. `user-invocable: false` = model only |
| Pre-approved tools | CC; "may vary" elsewhere | Lasts for the invoking turn; unlisted tools stay callable. Grok: "Does not grant or restrict tools" ([Grok TUI][groktui]) |
| Blocked tools | CC | `disallowed-tools`, for the rest of the turn |
| Hooks | CC | Registered when the skill is invoked; they then last until you exit or leave the conversation ([hooks][hooks]) |
| Run in a subagent | CC | `context: fork` plus `agent`. Sees no conversation history and needs an explicit task |
| Live data injection | CC | `` !`command` `` runs before the model sees the skill; does not work in claude.ai or the API |
| Arguments, path triggers, model/effort override | CC | `$ARGUMENTS`, `paths`, `model`, `effort` |
| Bundle agents, hooks and MCP servers | CC | Adding `.claude-plugin/plugin.json` to a skill folder makes it load as a plugin |

### Limits and budgets in CC

All from [CC skills][ccskills]:

- `SKILL.md` under 500 lines (a recommendation, not a cap).
- `description` + `when_to_use` is cut at 1,536 characters in the listing.
- The whole listing gets 1% of the context window. Names always stay; on overflow, descriptions of the least-used skills are dropped first.
- After compaction, each invoked skill keeps its first 5,000 tokens, within 25,000 shared. The docs therefore advise putting key instructions near the top.
- The Skills API allows at most 20 skills per request ([enterprise][enterprise]).

### What a skill cannot do that other mechanisms can

| Mechanism | What it has that a skill lacks |
| - | - |
| **Subagent** | A separate context window and its own system prompt; a real tool allowlist (`tools`); `permissionMode`, `maxTurns`, persistent `memory`, `isolation: worktree`, its own `mcpServers` ([sub-agents][subagents]). A forked skill *borrows* these from the agent type it names |
| **Hook** | Determinism. "An instruction like 'never edit `.env`' in CLAUDE.md or a skill is a request, not a guarantee" ([features][features]) |
| **MCP** | The connection and authentication to an external system, and typed tools |
| **Plugin** | One versioned, installable unit with namespacing, for many repos ([plugins][plugins]) |
| **AGENTS.md / CLAUDE.md** | Guaranteed presence every session. A skill loads only if the model picks it or the user names it. Root CLAUDE.md is re-read after compaction ([memory][memory]) |

**Inference:** the two losses that matter most when turning an agent spec into a skill are *guaranteed loading* (a skill may not trigger) and *enforced tool restriction* (`allowed-tools` looks like an allowlist but is not one).

## 2. Anthropic on when to use each, and on skills versus agents

### When to use each

From [features overview][features]:

| Trigger | Add |
| - | - |
| Claude gets a convention or command wrong twice | CLAUDE.md |
| You paste the same playbook for the third time | Skill |
| You keep copying data from a system Claude can't see | MCP server |
| A side task floods the conversation with output | Subagent |
| Something must happen every time without asking | Hook |
| A second repository needs the same setup | Plugin |

The last row bears directly on this repo, which serves about 14 consumers. Anthropic's own practice post says checking skills into repos suits "smaller teams working across relatively few repos", and that a plugin marketplace suits scale ([lessons][lessons]).

Skill or subagent: use a subagent when a side task "would clutter your main conversation"; use a skill "when you want the procedure to play out inside the main thread so you can see and steer each step" ([steering][steering]).

### Skills versus agents

- **Jan 2026** ([building][building]): "instead of building a separate agent for every domain, we now build general agents that work through code." The stated architecture has four layers: agent loop, runtime, MCP servers, skills library. The post links a talk titled "Don't Build Agents, Build Skills Instead".
- **Oct 2026** ([fold][fold]): fold "routers, planners, and domain subagents into the main agent loop". Method: turn each subagent's prompt into a skill and its API calls into MCP tools, one at a time, against an eval. Keep the subagent "only if the folded version scores worse".
- **Same post, when to keep subagents:** measurable degradation from context bloat; parallel tasks needing fresh contexts; or trouble selecting tools or conflicting instructions.
- **A caution in it:** folding one subagent "lowered latency, but also broke a process that had been passing", and the break showed up in only one run of two.
- **Jan 2026** ([multi-agent][multi]): multi-agent setups "typically use 3-10x more tokens" than single-agent for equivalent tasks.
- **CC best practices, current** ([best practices][ccbest]): "Use subagents to protect your context window" is listed as *outdated* advice. They are "still great for parallel work, keeping noisy output out of your way, and independent review".

**Evidence quality:** the "frequently outperformed" claim is vendor-reported. No dataset, customer names or effect sizes are given beyond one "roughly 2x faster" example. It also concerns agents built on Claude Platform; applying it to repo-level coding agents is inference.

## 3. AGENTS.md/CLAUDE.md versus a skill

### What belongs where

- **Keep in CLAUDE.md:** "facts Claude should hold in every session: build commands, conventions, project layout, 'always do X' rules." Move an entry out "if [it] is a multi-step procedure or only matters for one part of the codebase" ([memory][memory]).
- **Procedures:** "A 30-line procedure in CLAUDE.md. Procedures belong in skills." ([steering][steering])
- **Never-do rules:** "an instruction is the wrong tool"; use hooks or permissions ([steering][steering]).
- **Newer and stricter:** include only "what Claude couldn't work out from the code itself". "Describe your architecture and file layout in `CLAUDE.md`" is now listed among things you can *stop* doing ([best practices][ccbest]). `/doctor` proposes cutting directory layouts, dependency lists and architecture overviews ([memory][memory]).
- **Sources disagree here.** The June 2026 [steering post][steering] and the memory page still list directory or project layout as suitable content.
- **OpenAI agrees on the split:** AGENTS.md for durable guidance, "Keep it small"; skills for "repeatable workflows" ([Codex customization][codexcustom]).
- **Google:** "Write a rule for constraints and invariants … Write a skill for multi-step workflows" ([Antigravity rules][agrules]).

### Size limits by tool

| Tool | AGENTS.md / CLAUDE.md limit |
| - | - |
| Claude Code | Target under 200 lines. `/status` warns from 40,000 chars per file on a 200K window. Files over 4 MiB are skipped. Subdirectory files that load on demand are cut at 40,000 chars (200K window) or 150,000+ (1M window) ([memory][memory]) |
| Codex | Stops adding files at 32 KiB *combined* by default (`project_doc_max_bytes`) ([Codex AGENTS.md][codexagents]) |
| Antigravity | Truncates any file over 24,000 bytes; 20,000-token total rules budget ([rules][agrules]) |
| Grok TUI | "no size cap; short, specific instructions are followed more reliably" ([project rules][grokrules]) |

Splitting with `@path` imports does not help in CC: "imported files load together with the CLAUDE.md that imports them" ([memory][memory]).

### How this repo's current numbers compare (local files)

- `make-AGENTS.md` Principle 2 sets 800 lines/8k tokens (soft), 1200 lines/12k tokens (hard) and 30KB target/40KB maximum.
- This repo's `AGENTS.md` is 295 lines and 29,765 bytes: over Anthropic's line target and over Antigravity's 24,000-byte cut.
- `handoffs/HANDOFF_agents-md-threshold-update.md` says CC stops auto-including AGENTS.md above roughly 12-16k tokens. **I found no such limit in current docs.** That July observation also predates CC's native AGENTS.md support (2026-09-18), so it may describe a different mechanism. Treat it as unverified for current versions.

### How Claude Code treats AGENTS.md

All from [memory][memory]; release date from the [changelog][changelog].

- Native since v2.1.277 (2026-09-18); extended to Bedrock and telemetry-off sessions in v2.1.281.
- **Default:** AGENTS.md is read only if no `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` exists in the working directory or above. Otherwise only the CLAUDE.md files load. `~/.claude/CLAUDE.md` does not count.
- The **Project instructions** setting can load both. It is ignored in project settings files, so a repo cannot set it for its users.
- A CLAUDE.md containing `@AGENTS.md` still works and is documented as fine to leave.
- A CLAUDE.md that only *tells* Claude to read AGENTS.md is unreliable: it is seen "only if it decides to open the file".
- Not read: `AGENTS.override.md` (which Codex does read) and `AGENTS.local.md`.

Local check: `racerx-liveries`, `racerx-stream` and `vedit` each have a one-line `CLAUDE.md` importing `@AGENTS.md`, which works. I could check only the repos cloned beside this one.

### The AGENTS.md standard

[agents.md][agentsmd] describes "a README for agents": build steps, tests and conventions. I saw no mention of skills on the page.

## 4. Portability of SKILL.md

| Product | Supports SKILL.md | Project location | User location |
| - | - | - | - |
| Claude Code ([docs][ccskills]) | Yes | `.claude/skills/` | `~/.claude/skills/` |
| OpenAI Codex ([docs][codexskills]) | Yes | `.agents/skills/`, cwd up to repo root | `~/.agents/skills/`; admin `/etc/codex/skills` |
| OpenAI API ([docs][oaiapi]) | Yes | Uploaded through `/v1/skills`, mounted in hosted shell | n/a |
| OpenAI Agents SDK ([docs][oaisdk]) | Yes, as a sandbox-agent `Skills` capability | You pass the source; staged under `.agents` | n/a |
| Gemini CLI ([docs][gemini]) | Yes | `.gemini/skills/` or `.agents/skills/` (the latter wins) | `~/.gemini/skills/` or `~/.agents/skills/` |
| Google Antigravity ([docs][agskills]) | Yes | `.agents/skills/` (legacy `.agent/skills`) | `~/.gemini/config/skills/`, `~/.agents/skills/` |
| Google ADK ([docs][adk]) | Yes, via `SkillToolset`; experimental in TypeScript and Kotlin | You pass a directory | n/a |
| Grok Build, Agents Window ([docs][grokaw]) | Yes | `.agents/skills/`, `.cursor/skills/`; also `.claude/skills/`, `.codex/skills/` | same names under `~` |
| Grok Build, Terminal UI ([docs][groktui]) | Yes | `.grok/skills/`; also "automatically reads Claude Code … skills" | `~/.grok/skills/`, `~/.agents/skills/` |

Points that affect generators:

- **No single project folder covers everything.** `.agents/skills/` is "a widely-adopted convention", but the spec does not mandate locations ([agentskills.io][asclient]). CC's location table omits it. CC does follow symlinked skill folders ([CC skills][ccskills]). **Inference:** symlinking `.claude/skills/<name>` to `.agents/skills/<name>` would serve both. I did not test it, and CC's docs warn that committed symlinks can break on Windows (said there of `CLAUDE.md`).
- **Codex hides descriptions.** From CLI 0.176.0 "the default list includes only names and locations". OpenAI's example is renaming `release` to `write-release-notes` ([Codex skills][codexskills]).
- **Hard read limits in Antigravity:** 800 lines or 45 KiB per file read; preloaded bodies cut at 24,000 bytes; 20,000 tokens shared across skills, subagents and MCP tools ([docs][agskills]).
- **Same field, different meaning.** In Grok's TUI, `user-invocable: false` hides a skill "from you *and from the model*". In CC it hides it from the user only ([groktui][groktui], [ccskills][ccskills]).
- **Vendor metadata:** Codex puts invocation policy in `agents/openai.yaml` (`allow_implicit_invocation`), not in frontmatter.
- **Gemini CLI status:** its site says it "was replaced by Antigravity CLI on June 18th, 2026" for unpaid-tier and Google One users ([site][geminisite]).
- **Governance:** Anthropic published the standard in Dec 2025 and donated it to the Agentic AI Foundation on 2026-10-22; "more than 70 agent platforms" claimed ([building][building]).
- **Surfaces don't sync.** Custom skills uploaded to one Claude surface "are not automatically available on others" ([overview][overview]).

## 5. Skill-building skills

I read both from the installed copies and compared them with GitHub on 2026-12-20.

| | Anthropic `skill-creator` | Pocock `writing-for-agents` |
| - | - | - |
| What it is | An end-to-end workflow | A flat reference on writing quality |
| Scope | Skills only | Any agent-read document: skills, AGENTS.md, CLAUDE.md, docs |
| What it does | Interviews you, drafts, runs with-skill and baseline subagents, grades, benchmarks, opens a review page, tunes the description, packages | Supplies concepts and tests: context pointers, context vs cognitive load, information hierarchy, completion criteria, leading words, no-op pruning |
| Skill mechanics | Anatomy, progressive disclosure, 500-line limit, description advice | `SKILL-MECHANICS.md` (22 lines): model- vs user-invoked, when to split, router skills |
| Evaluation | Core feature | None: "There is no automated eval" ([docs page][pocockdocs]) |
| Size | 485-line SKILL.md plus Python scripts, three grader/analyzer prompts, HTML viewer | 81-line SKILL.md plus the 22-line file |
| Dependencies | Python; subagents for full runs; the `claude` CLI for description tuning | None |
| Licence | Apache 2.0 | MIT, © 2026 Matt Pocock |
| Installed vs GitHub | SKILL.md identical to upstream; only the copyright line of `LICENSE.txt` differs from anthropics/skills | Identical; plugin is 1.3.1 installed, 1.3.2 upstream |

### Where they disagree

- **Descriptions.** skill-creator wants them "a little bit 'pushy'", listing many contexts, because Claude tends to "undertrigger". Pocock wants "one trigger per branch" with synonyms collapsed, because every word costs context each turn. The trigger evals in section 6 are the way to settle a specific case.
- **User-invoked skills.** skill-creator does not discuss `disable-model-invocation`. Pocock makes it a main design choice.
- **Shared ground.** Both push pruning and moving reference material into separate files.

### Suitability for consumer repos

- **Using them:** both install as CC plugins from `claude-plugins-official`. A repo can enable a plugin in its committed settings, but each collaborator still installs it ([plugins][plugins]), and a CC plugin does not by itself reach Codex or Antigravity users.
- **Vendoring `writing-for-agents`:** easy. Small, self-contained, frontmatter limited to `name` and `description`, and it already ships a Codex `agents/openai.yaml`. MIT requires keeping the copyright and permission notice. The licence sits at the repo root, not in the skill folder, so a bare folder copy would omit it.
- **Vendoring `skill-creator`:** permitted under Apache 2.0 (keep the licence, mark changed files). It is heavy and its automated parts are Claude-specific: `improve_description.py` shells out to `claude -p`. Codex, Gemini CLI and Grok each ship their own creator (`$skill-creator`, `skill-creator`, `/create-skill`).
- **Inference:** `writing-for-agents` fits a generator's *output standard*; skill-creator fits a *maintainer's workbench* in this repo. Copying either into 14 repos would recreate the snapshot-drift problem this repo already manages for its discipline files.

### Is there a separate Pocock skill for writing skills?

No, not today. From the repo's [CHANGELOG][pocockcl] and git history:

1. `write-a-skill`: a process plus template with a 100-line SKILL.md limit. Removed in 1.0.0.
2. `writing-great-skills`: its replacement.
3. `writing-for-agents`: renamed and widened, marked breaking, "no alias". The changelog places this in 1.2.0; the docs page says "until v1.1".

`skills/deprecated/` now contains only a README. The in-progress `writing-beats`, `writing-fragments` and `writing-shape` skills are about prose and articles, going by their descriptions. His `retro` skill loads `writing-for-agents` before proposing skills or steering files.

### A counterpoint from Anthropic

"You don't need special system prompts or a 'writing skills' skill to get Claude to help create Skills" ([authoring best practices][plbest]). Agentskills.io adds the limit: generating a skill *without domain context* yields "vague, generic procedures" ([guide][asbest]). **Inference:** the value of a skill-building skill is mainly in testing and pruning, not in producing the format.

## 6. How skills are tested

**The shared method** is a baseline comparison: the same realistic prompts in fresh sessions, with and without the skill. Two things are measured separately: does it *trigger*, and is the *output* better ([CC skills][ccskills]).

| Source | What it prescribes |
| - | - |
| [Authoring best practices][plbest] | Write evals *before* extensive documentation; at least three scenarios; test on Haiku, Sonnet and Opus |
| [agentskills.io output evals][aseval] | Start with 2-3 cases in `evals/evals.json`; add assertions after the first run; record pass rate, time and tokens; blind A/B for versions |
| [agentskills.io trigger evals][astrigger] | About 20 queries, half should-trigger and half near-misses; 3 runs each; 0.5 trigger-rate threshold |
| [skill-creator][screator] | Automates both; splits trigger queries 60/40 train/test to avoid overfitting |
| [`claude plugin eval`][cceval] | CC v2.1.269+. Runs each case 3 times with and 3 without the plugin, reports the difference, exits non-zero below a threshold for CI. Needs a plugin manifest |
| [Enterprise guide][enterprise] | 3-5 queries per skill; also test *coexistence*, since a new skill can steal triggers from others |
| [OpenAI][oaieval] | Same idea: "a prompt → a captured run … → a small set of checks → a score" |

- The skill-creator and `claude plugin eval` formats "aren't interchangeable" ([CC skills][ccskills]).
- Static checks: `skills-ref validate` ([spec][spec]) and `claude plugin validate <dir>` ([CC skills][ccskills]). `/skill-doctor` reports each skill's cost and use.
- Anthropic separates *capability uplift* skills, which may become unnecessary as models improve, from *encoded preference* skills, which last but are "only as valuable as their fidelity to your actual workflow" ([skill-creator post][screatorpost]). **Inference:** most of this repo's generators would produce the second kind.
- The platform page says there is no built-in way to run evals; CC's docs now describe one. The platform page looks out of date for CC users.

## 7. Local facts that bear on a migration

- The `make-*.md` generators carry frontmatter described in `AGENTS.md` as agentskills.io style, but they are not valid skills under the spec. They are not `SKILL.md` files in matching folders, names use underscores (`make_agent`), and `version`, `author`, `skill_type`, `platforms` and others sit at top level, outside the six allowed fields.
- `make-agent.md` is 1,286 lines and `make-AGENTS.md` is 512, both above the 500-line SKILL.md guidance.
- `make-AGENTS.md` requires an "Active Context" section and describes it as the one that "decays fastest and matters most". No vendor source I read recommends dated status content in an always-loaded file. None explicitly forbids it either.

## Open questions

1. **Does skills-first beat the current specs here?** Only an eval on real consumer-repo tasks would answer that. The published evidence is vendor-reported and from a different setting.
2. **How reliably would behavioural rules trigger as a skill?** The four "no-override" principles must always apply, which points to AGENTS.md or hooks rather than an on-demand skill (inference from section 2).
3. **Which tools do the 14 consumer repos actually use?** That decides whether CC-only features and a plugin are acceptable, or whether the six spec fields and `.agents/skills/` are the ceiling.
4. **Does the 12-16k-token auto-include limit still exist?** Test on a current CC version with `/context all`.
5. **Does CC load `.agents/skills/`?** The docs' location table omits it; I did not test it.

## Not reached or not verified

- The talk "Don't Build Agents, Build Skills Instead" (video): title only. If a spoken 80% figure exists, it could be there.
- The PDF behind Anthropic's "Complete guide to building skills": I read only its landing page.
- `agentskills.io/clients`: the client list is rendered by script, so I could not extract it; vendor docs were used instead.
- `platform.claude.com/.../agent-skills/claude-api.md` and `docs.grok.com/build/features/skills`: 404. The equivalent Grok page was found elsewhere.
- I did not run either skill, any validator or any eval. A combined command that included running skill-creator's `quick_validate.py` was blocked by the permission system and I did not retry it. The six-field rule comes from reading that script's source and the CC docs.
- Third-party commentary was not consulted.

[building]: https://claude.com/resources/articles/building-agents-with-skills-equipping-agents-for-specialized-work
[fold]: https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop
[multi]: https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them
[steering]: https://claude.com/resources/articles/steering-claude-code-skills-hooks-rules-subagents-and-more
[screatorpost]: https://claude.com/resources/articles/improving-skill-creator-test-measure-and-refine-agent-skills
[lessons]: https://claude.dev/blog/lessons-from-building-claude-code-how-we-use-skills/
[features]: https://code.claude.com/docs/en/features-overview
[ccskills]: https://code.claude.com/docs/en/skills
[subagents]: https://code.claude.com/docs/en/sub-agents
[hooks]: https://code.claude.com/docs/en/hooks#hooks-in-skills-and-agents
[plugins]: https://code.claude.com/docs/en/plugins/overview
[memory]: https://code.claude.com/docs/en/memory
[ccbest]: https://code.claude.com/docs/en/best-practices
[cceval]: https://code.claude.com/docs/en/plugin-evals
[changelog]: https://code.claude.com/docs/en/changelog
[overview]: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
[plbest]: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
[enterprise]: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/enterprise
[spec]: https://agentskills.io/specification
[asclient]: https://agentskills.io/client-implementation/adding-skills-support
[asbest]: https://agentskills.io/skill-creation/best-practices
[aseval]: https://agentskills.io/skill-creation/evaluating-skills
[astrigger]: https://agentskills.io/skill-creation/optimizing-descriptions
[agentsmd]: https://agents.md/
[screator]: https://github.com/anthropics/skills/tree/main/skills/skill-creator
[pocockcl]: https://github.com/mattpocock/skills/blob/main/CHANGELOG.md
[pocockdocs]: https://github.com/mattpocock/skills/blob/main/docs/productivity/writing-for-agents.md
[codexskills]: https://learn.chatgpt.com/docs/build-skills
[codexagents]: https://learn.chatgpt.com/docs/agent-configuration/agents-md
[codexcustom]: https://learn.chatgpt.com/docs/customization/overview
[oaiapi]: https://developers.openai.com/api/docs/guides/tools-skills
[oaisdk]: https://openai.github.io/openai-agents-python/sandbox/guide/
[oaieval]: https://developers.openai.com/blog/eval-skills
[gemini]: https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/skills.md
[geminisite]: https://geminicli.com/docs/cli/skills/
[agskills]: https://antigravity.google/docs/skills/
[agrules]: https://antigravity.google/docs/rules/
[adk]: https://adk.dev/skills/
[groktui]: https://docs.grok.com/build/features/skills-plugins-marketplaces
[grokrules]: https://docs.grok.com/build/features/project-rules
[grokaw]: https://docs.grok.com/build/agents-window/skills
