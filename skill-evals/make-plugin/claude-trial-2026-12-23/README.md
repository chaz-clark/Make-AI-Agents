# Claude Code trial of the demo plugin, 2026-12-23

Plugin: `make-ai-agents-demo` 0.1.0 (the `make-skill` skill), built by `make-plugin`'s packager. Claude Code 2.1.352. Nothing was published.

| Step | Result |
|---|---|
| `claude plugin validate --strict` (plugin and local marketplace) | Pass |
| `package_plugin.py check` | Pass |
| Install from a local marketplace, project scope, in an empty git repo | Pass; removed afterwards, settings back as before |
| Real request with the installed plugin (`installed-request.md`) | Pass: the Skill tool loaded `make-ai-agents-demo:make-skill`, and the reply followed its steps (form, owner and goal, tests first, with-and-without runs) |
| `claude plugin eval`, 3 runs per arm, no-plugin baseline (`plugin-eval.json`) | With the plugin 0.75, without 0.25; mean gain 0.5; cost $2.17 |

Per case (`eval-cases/`):

| Case | With | Without |
|---|---|---|
| `date-rule`: a rule for every session, not a skill | 3/3 | 0/3 |
| `release-notes`: plan names owner and goal, tests with and without | 3/3 | 0/3 |
| `near-miss`: unrelated question, skill must stay out | 3/3 | 3/3 |
| `package-skill`: the demo's original case | 0/3 | 0/3 |

**Failure: `package-skill`.** The case asks to package a skill, which is `make-plugin`'s job, not `make-skill`'s, and it allows only read-only tools for 5 turns, so no run could build or validate anything; two runs hit the turn limit. The case tests the wrong plugin, not a fault in the skill. Replace it, or move it to a plugin that holds `make-plugin` and give it write and Bash access.
