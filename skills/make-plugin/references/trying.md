# Trying a plugin locally

Commands change between versions: check `claude plugin --help` and `codex plugin --help` first, and record `claude --version` and `codex --version` with the results. Last run with Claude Code 2.1.352 and Codex 0.179.0.

## Set up a local marketplace

In a scratch folder, not the repo:

```text
trial/
├── .claude-plugin/marketplace.json
└── plugins/<name>/        copy of the built plugin
```

```json
{"name": "local-trial", "description": "Local trial", "owner": {"name": "Local"},
 "plugins": [{"name": "<name>", "source": "./plugins/<name>"}]}
```

Codex reads the same file.

## Claude Code

1. `claude plugin validate --strict` on the plugin folder and on `trial/`. It accepts some mistakes, such as a wrong `$schema`, so it doesn't replace the packager's checks.
2. In a new, empty git repo: `claude plugin marketplace add <trial> --scope project`, then `claude plugin install <name>@local-trial --scope project`.
3. Run a real request there with `claude -p "<request>" --output-format stream-json --verbose`. The log must show the Skill tool loading `<name>:<skill>`; a good answer alone doesn't prove it.
4. Uninstall, remove the marketplace, and check that the user's plugin list is as it was.

A temporary `CLAUDE_CONFIG_DIR` keeps an install fully apart, but has no login, so a skill can't run there. Don't copy credentials into it.

## Compare with no plugin

`claude plugin eval` reads cases from `evals/` inside the plugin. Add them to a scratch copy, so they don't ship. One folder per case:

```text
evals/<case>/prompt.md            frontmatter: name, allowed_tools: [Read, Glob, Grep, Skill], max_turns; body: the request
evals/<case>/graders/<check>.md   frontmatter: type: llm; body: "Pass only if ..."
```

Include a case where the skill should stay out: a grader with `type: tool_used`, `tool: Skill`, `min: 0`, `max: 0`, `arm: both`.

```bash
claude plugin eval <copy> --trust-plugin --no-publish --runs 3 -j 4 --max-cost-usd 10 --json results.json
```

`--trust-plugin` runs the plugin's code as the user, so use it only on a plugin built here. `--no-publish` matters: without it the report can be uploaded to claude.ai. `aggregates.meanDelta` in the JSON is the gain over no plugin. When a check fails, read the reply before blaming the skill; a check that demands exact wording fails good work.

## Codex

1. `codex plugin marketplace add <trial>`, then `codex plugin add <name>@local-trial`. "Missing or invalid plugin.json" can mean the manifest's `$schema` is newer than this Codex supports: 0.179.0 takes Agent Plugins 1.0.0, not 1.1.0.
2. Run `codex exec --json --ephemeral --sandbox read-only -o reply.md "<request>" </dev/null` in an empty git repo. The log must show it reading the skill's `SKILL.md` from the plugin cache. Try once naming the skill (`$<skill>`) and once without: Codex may pick a different skill for the same request.
3. Remove the plugin and the marketplace, and compare `~/.codex/config.toml` with a copy taken before.
