# Codex trials of make-plugin's output

Codex 0.179.0, model GPT-6-Luna (medium). Each trial installed from a local marketplace and was removed afterwards; `~/.codex/config.toml` was compared with a copy taken before. Nothing was published.

| Trial | Result |
|---|---|
| Install a plugin whose `plugin.json` uses Agent Plugins **1.1.0** | **Fail**: "missing or invalid plugin.json" |
| Install with **1.0.0**, with no `$schema`, or with no root manifest | Pass (Codex reads `.claude-plugin/plugin.json` too) |
| `make-skill` plugin: skill listed and loaded from the plugin cache | Pass; for a release-notes request without naming it, Codex chose its own `skill-creator` instead |
| `add-source-doc` demo: skill loaded and its script ran a dry run | Pass, with `--sandbox workspace-write` and network on; in read-only mode the sandbox blocked `uv` |
| Packaging request in a repo copy, skill not named | Loaded `make-plugin` itself; the built plugin passed `package_plugin.py check` |

`make-plugin`'s packager writes 1.0.0 for this reason.
