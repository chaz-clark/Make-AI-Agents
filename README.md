# Make AI Agents

Skills that turn the AI tool you already use — Claude Code, Cursor, Codex, Antigravity, GitHub Copilot — into a specialist for the project in your current repo. Each agent gets one goal, a short `AGENTS.md`, and small skills it loads when they're needed. Bring the skills into your repo, describe the agent you want, and your AI builds it. No daemon to install, no system to maintain, no vendor account holding the definition hostage.

Built for developers, designers, and faculty who want their AI assistant to consistently behave like a specialist for a specific project — and want that "specialist definition" to live with the code, not in a vendor account.

---

# What you can do with it

- **Build an agent for your project** by describing it in conversation: one goal, its boundaries, and the skills it needs. The `make-agent` skill writes the `AGENTS.md` and the skills.
- **Turn a procedure into a skill** your AI tool loads when it's needed, tested with and without the skill before it counts as done (`make-skill`).
- **Write or slim down an `AGENTS.md`** so every AI tool that opens the repo gets the same short constitution (`make-agents-md`).
- **Spend less usage** by having your main agent hand well-defined pieces to cheaper workers, its own small-model subagents or another tool's agent named in a "Workers" line in `AGENTS.md`, while it keeps the planning, review and merge (`delegate`).
- **Share finished skills** with coworkers as a plugin they install with one command (`make-plugin`; it never publishes without your go).
- **Keep it portable** across Claude Code, Codex, Cursor, Antigravity, GitHub Copilot and any tool that reads `AGENTS.md` and Agent Skills.

The full list is the skills index in [`AGENTS.md`](AGENTS.md#skills).

---

# Getting started

Three small choices and the templates are usable:

1. **Pick an IDE** — the app where you open files and talk to your AI assistant.
2. **Pick an AI assistant** — use whichever subscription you already have, so you don't pay twice.
3. **Get the skills into your project** — your AI walks you through it (recommended), or do the steps yourself.

You don't have to be a frameworks expert. The AI handles the structure; you describe the agent you want.

---

## Step 1 — Pick your IDE

An **IDE** is the app you'll work in. Pick one, download it, install it like any other application.

| If you… | Use | Free? | Download |
|---|---|---|---|
| **have no strong preference** *(the safe default)* | **Visual Studio Code** — the standard, with the largest selection of AI assistant extensions | yes | [code.visualstudio.com](https://code.visualstudio.com/) |
| **want the AI to drive** *(and want a generous free option built in)* | **Antigravity IDE** — Google's agent-first IDE; Gemini is built in, no separate extension needed | yes (public preview, full Gemini 3 Pro) | [antigravityide.org](https://antigravityide.org/) |
| **work in R / Python / Quarto** | **Positron** — Posit's data-science IDE, with built-in *Positron Assistant* | yes | [positron.posit.co](https://positron.posit.co/download.html) |

> ⚠️ **About Antigravity IDE:** it has Gemini built in and is locked to Gemini — you cannot plug a ChatGPT, Claude, or Copilot subscription into it. Pick Antigravity if you're happy using Gemini. If you have a ChatGPT, Claude, or Copilot subscription you want to use, pick **Visual Studio Code** here and the matching extension in Step 2.

---

## Step 2 — Pick your AI assistant

Use the subscription you **already have** so you don't pay twice. In your IDE, open the **Extensions panel**, search by the name below, click **Install**, then **sign in** when it prompts you.

| You already have… | Install this | Sign in with | Link |
|---|---|---|---|
| **ChatGPT** *(Plus / Pro / Business / Edu / Enterprise)* | **Codex – OpenAI's coding agent** | your ChatGPT account | [Marketplace listing](https://marketplace.visualstudio.com/items?itemName=openai.chatgpt) |
| **Claude** *(Pro / Team / Max)* | **Claude Code** *(official Anthropic extension)* | your Claude account | [Marketplace listing](https://marketplace.visualstudio.com/items?itemName=anthropic.claude-code) |
| **GitHub Copilot** | **GitHub Copilot** + **GitHub Copilot Chat** | your GitHub account | [Copilot](https://marketplace.visualstudio.com/items?itemName=GitHub.copilot) · [Copilot Chat](https://marketplace.visualstudio.com/items?itemName=GitHub.copilot-chat) |
| **None of those** | Use **Antigravity IDE** instead of VS Code (from Step 1) — it's free, no extension to install, Gemini is built in | a Google account | [antigravityide.org](https://antigravityide.org/) |

> 💡 **Common mix-up:** GitHub Copilot is a *separate* Microsoft/GitHub subscription — it does **not** connect to a ChatGPT account. If you have ChatGPT Plus, install **Codex** (first row); if you have Copilot, install **Copilot** (third row).

> 📓 **Positron users:** Positron has a built-in **Positron Assistant** — skip Step 2 and go to Step 3.

---

## Step 3 — Get the skills into your project

Pick the path that fits your comfort level. Most people use Option A.

### Option A — Start here: your agent sets it up

Open your existing project in the IDE you set up in Steps 1-2, then give your AI assistant this prompt:

> *"Help me set up Make AI Agents for this project. Clone https://github.com/chaz-clark/Make-AI-Agents into a `Make-AI-Agents/` folder, gitignore it, read its `AGENTS.md`, then use its `make-agent` skill to help me build an agent for this repo."*

The agent clones the repo, reads it, and starts asking about the agent you want: its goal, what's out of scope, and what it needs to do.

### Option B — Manual setup

```bash
git clone https://github.com/chaz-clark/Make-AI-Agents.git
echo "Make-AI-Agents/" >> .gitignore
```

Copy the skills you want from `Make-AI-Agents/skills/` into the folder your tool reads skills from: `.claude/skills/` for Claude Code, `.agents/skills/` for Codex and most others. Then ask for what you want in conversation.

### Option C — A colleague is setting it up for you

Describe the agent you want: its one goal, who it's for, what it must not do, and the jobs it does again and again. They'll do the rest.

---

# Your first agent (walkthrough)

**Goal:** end with an `AGENTS.md` and one tested skill, so any AI tool that opens your repo acts as your project's specialist.

**Ask your agent:**

> *"Use make-agent to set up an agent for this repo. It helps our analysts write the weekly data report."*

It will question you until the design is settled. A typical exchange:

> **AI:** "What's the one goal? And what's out of scope: should it ever send the report, or only draft it?"
>
> **You:** "Draft it. Never send anything."
>
> **AI:** "What does it do every week, step by step?"
>
> **You:** "Pull the numbers from `data/weekly.csv`, compare with last week, write the summary in our template."
>
> **AI:** "That's a procedure, so it'll be a skill, `write-weekly-report`. The never-send rule goes in `AGENTS.md`, because it must hold in every session. Go?"

**Result:** an `AGENTS.md` with the goal, scope and always-on rules, and a `skills/write-weekly-report/` skill tested with and without it. Ask *"check this agent"* to have `make-agent` run its checks.

---

# Common things to ask your agent

State the outcome; the agent picks the skill.

| You want to… | Ask your agent (example) |
|---|---|
| **Build an agent** | *"Set up an agent for this repo that reviews student submissions against the rubric."* |
| **Turn a repeated correction into a skill** | *"We keep explaining how to write release notes. Make that a skill."* |
| **Decide what something should be** | *"Should 'never commit API keys' be a skill or a hook?"* (a hook: it's a hard rule) |
| **Write or slim down `AGENTS.md`** | *"Our AGENTS.md is too long. Slim it down."* |
| **Share skills** | *"Package our review and research skills so coworkers can install them."* |
| **Learn from others** | *"Benchmark our release-notes skill against the best examples out there."* |

---

# Using with AI coding tools

Any AI tool that supports the `AGENTS.md` convention reads the constitution; tools that support Agent Skills (Claude Code, Codex, GitHub Copilot and others) load the skills from their skills folder when a request matches.

| Tool | How it loads |
|---|---|
| Claude Code, Cursor, Aider, Antigravity, Codex, Windsurf, Zed, Amp | Automatic — just open the repo |
| VS Code + GitHub Copilot | Set `chat.useAgentsMdFile: true` in user settings (one-time) |
| Gemini Enterprise Agent Platform | Native — Google standardized on this exact shape in April 2026 |

Once loaded, ask in conversation. Outcome-language, not file paths.

---

# What this is (and what it isn't)

**This is** a set of skills, plus the short constitution each agent gets, in plain Markdown that any agentic AI tool reads.

- **An agent** is one goal with boundaries: an `AGENTS.md` and the skills that serve that goal. It orchestrates its skills; connects to outside software through the vendor's MCP server (or a skill calling its API); and uses subagents and hooks only when a skill isn't enough.
- **A skill** is a folder with a `SKILL.md` (and any scripts or references) that the tool loads when it's needed. It counts as done only when tests show it helps.

**This is NOT** a runtime. It doesn't run agents or install a daemon; your AI tool does the work.

If you need *scheduled / background* runs (cron jobs, Telegram bots, webhooks), the sibling project **[AgentJ](https://github.com/chaz-clark/agentj)** runs agents on a schedule.

---

## Suggested folder layout (your project)

```
project/
├── AGENTS.md                 # the agent's constitution: goal, scope, always-on rules, skills index
├── CLAUDE.md                 # one line, @AGENTS.md, for Claude Code
├── skills/<skill>/SKILL.md   # each skill, with its evals/ and any scripts/ or references/
├── .claude/skills/           # copies for Claude Code
└── .agents/skills/           # copies for Codex and most other tools
```

## This repo's structure

```
Make-AI-Agents/
├── AGENTS.md                  # this repo's constitution and skills index
├── skills/                    # the skills (canonical); copies in .claude/skills/ and .agents/skills/
├── skill-evals/               # each skill's with/without test results
├── scripts/                   # check.py (run by CI and pre-commit), generate_adapters.py, the git guard hook
├── knowledge/                 # behavioral-discipline.md, source-docs-index.md, learned/ lessons
├── source-docs/               # 104 cached vendor docs (Anthropic, OpenAI, Google, xAI, GitHub, open standards and more)
├── update-agents/             # fetch_doc.py, and the retired refresh specs (pointers)
├── make-*.md                  # older prompt templates, now pointers to the skills (see AGENTS.md)
└── make-gems/                 # retired Gemini Gem templates, kept until after June 2027
```

---

# Behavioral discipline (baked into every agent)

Every agent built here inherits a behavioral discipline drawn from the **Toyota Production System** (system level) and **Andrej Karpathy's coding-agent guidelines** (worker level). It makes agents **visible** (you see what they do), **predictable** (no silent claims) and **correctable** (failures stop and surface).

The principles (P-001 to P-011), when each applies and when each can be overridden, are in [`knowledge/behavioral-discipline.md`](knowledge/behavioral-discipline.md). `make-agents-md` keeps the rules with no override in every `AGENTS.md` it writes, and `make-agent` checks for them.

---

# Keeping the skills current

The skills are built from the vendors' own docs, cached in `source-docs/` and listed in `knowledge/source-docs-index.md`.

| To… | Use |
|---|---|
| Add a vendor doc page | the `add-source-doc` skill |
| Fetch one page | `uv run update-agents/fetch_doc.py <url>` (see its `--help`) |
| Refresh docs that are out of date | the `refresh-source-docs` skill; it reports which skills cite what changed |
| Refresh them every month, unattended | `python3 scripts/monthly_refresh.py install` (macOS): a dedicated clone and a launchd job for the 1st at 09:00 that opens a PR for you to merge; `status`, `run --dry-run` and `uninstall` too. If your home folder is on a drive with ownership off, it prints the `sudo` commands to install the job system-wide |
| Compare a skill with the best outside examples | the `benchmark` skill |

---

# Why per-repo agents — and how this compares to Hermes / OpenClaw

*This section is for evaluators picking between agent systems. Skip if you're just trying to ship.*

Tools like **Hermes** (Nous Research) and **OpenClaw** are full **agent systems** you install and run: a CLI, a daemon, a gateway process for Telegram/Discord, a centralized skills store in `~/.hermes/` or `~/.openclaw/`. Worth it if you want an unattended assistant that pings you on Telegram from a $5 VPS.

Make AI Agents takes the opposite shape: **portable agent specs that live in your repo and activate in whatever AI tool you already use.**

| | Hermes / OpenClaw | Make AI Agents |
|---|---|---|
| **Install** | uv, Python 3.11, Node.js, ffmpeg, MinGit, then the system itself; configure a provider, a gateway, and skills | **Zero.** Use whatever agentic CLI/IDE you already have. |
| **Where the agent lives** | A centralized store (`~/.hermes/skills/`) shared across projects | **In your repo,** as `AGENTS.md` + its skills. Each repo's agent is the repo's agent. |
| **Activation** | Run the system, talk to its CLI or gateway | **Open the repo in your tool.** The `AGENTS.md` is the agent's role — your tool reads it and acts on it. |
| **Lock-in** | Skills run in Hermes (or OpenClaw via migration) | **Open standard.** `AGENTS.md` is tool-agnostic; the same spec runs anywhere it's read. |
| **Maintenance** | Daemons, gateway processes, upgrades, dependency churn | **None of yours.** The host tool maintains itself. |
| **Unattended automation** (Telegram, cron) | ✅ Built-in | ❌ Not in this repo — but the sibling **[AgentJ](https://github.com/chaz-clark/agentj)** runs Make AI Agents specs on a schedule when you want that. |

**The trade is deliberate.** Make AI Agents gives up Hermes-style ambient presence (Telegram bots, gateway processes, VPS daemons) in exchange for three things its audience values more:

- **Zero install for the end user.** Non-technical faculty, students, and professionals using whatever AI tool is already on their laptop don't need to set anything up — they clone the repo and open it.
- **Per-project isolation by construction.** No global skill store to clobber across projects; each repo carries its own specialist.
- **True tool-portability.** Google's April 2026 *Gemini Enterprise Agent Platform* standardized on the exact shape Make AI Agents uses — *"subagents as Markdown + YAML in a repo, storable in a repository, enabling teams to standardize and version specialized agents."* The [Hermes Kanban v1 spec](https://github.com/NousResearch/hermes-agent/blob/main/docs/hermes-kanban-v1-spec.pdf) (§1.3) explicitly names this as a gap in their own approach — *"No portable file artifact yet."*

**Use Hermes / OpenClaw** if you're building an unattended Telegram-pingable assistant on a cloud VM.
**Use Make AI Agents** if you want repos that come with their own AI specialist, run in whatever tool you and your audience already use, and stay portable across tools. For scheduled or background execution, layer in **AgentJ**.

---

# FAQ

### Q1: Do I need an AI tool to use this?
The skills are plain Markdown, so you can read and copy them by hand, but they're written for an AI assistant to load and follow.

### Q2: What happened to the JSON + Markdown agent specs and the tiers?
They're retired. Agents are now an `AGENTS.md` plus skills, which every major AI tool reads natively. The old `make-*.md` files point to the skills that replaced them; see "Older files" in `AGENTS.md`.

### Q3: What's "NGAI"?
Short for **N**on-**G**eneral **AI**: turn a general AI into a specialist for one job. It's why each agent has one goal with boundaries.
