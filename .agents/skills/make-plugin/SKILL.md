---
name: make-plugin
description: Package finished, tested skills as a plugin other people or repos can install, for Claude Code, Codex and other Agent Plugins tools. Checks licence, secrets, private data and version, tries the plugin from a local folder, and publishes nothing without a go. Use when asked to share, bundle, package, version or release skills, or to check a plugin before it ships. Not for writing or improving a skill, installing someone else's plugin, or changing Claude Code's own interface.
license: MIT
metadata:
  owner-agent: make-ai-agents
  goal: Let other people and repos install this work safely, with nothing private in it and proof that it runs.
---

# Make a plugin

A plugin is a folder of finished skills with a manifest. It is ready when it has been installed from a local folder and its skill has run, not when it validates. If the repo has `knowledge/behavioral-discipline.md`, it applies throughout, above all P-002 (the go / no-go gate), P-003 (stop on defect) and P-010 (respect intent).

## 1. Decide whether to package

If the user asked for something else, such as a new skill, a script or a hook, open your reply by saying they need a plugin, not a new skill, and why a skill won't do: a skill can't install anything into someone else's project, and a plugin is how other people install and update finished skills with one command.

- **Used in one repo only:** no plugin. The repo's skills folder already does the job; say so and stop.
- **Skill not finished:** each skill needs recorded with-and-without results (`benchmark.json`) for its current version. If they are missing, say so and use `make-skill` first. Skills embedded unchanged from another author are exempt. A user may still want a trial build; call it a draft.
- **Tied to its repo:** read each skill and its scripts for paths, files, other skills or tools that only exist here. Whoever installs it won't have them. Bundle small missing pieces, or state the requirement in its `compatibility` field and the README. If the skill would need reworking to be useful to them, stop: say what won't work and why, and offer to build the general version with `make-skill`, because a reworked skill is a new, untested one.

Done when: you can name who will install it, which skills go in, and what each needs to run.

## 2. Settle the details

Get the plugin name, version, one-sentence description, licence and public author name from the repo where it states them. Ask for the rest in one message, with a recommended answer to each. Never choose a licence or a public name for the user. A skill copied from someone else keeps its own licence and copyright notice.

Start at `0.1.0`. For an update, raise the version: installed copies may not refresh otherwise.

Also ask whether any names, clients, courses or internal terms must not appear. Pass each as `--private`.

Done when: nothing above is a guess.

## 3. Build it

Run `scripts/package_plugin.py build --help`, then build into a new folder outside the skills folder, such as `dist/<name>`. The script writes the open Agent Plugins manifest and Claude Code's, copies the skills without their tests or cache files, and runs every check before writing anything.

If it blocks, report what it found, fix the cause in the original skill and build again. Get the user's go first when the fix changes how the skill behaves, such as where it gets a password. Don't edit the built copy, weaken a check, or route around it. If a finding looks like a false alarm, show the user the file and line. Only when they agree, pass `--allow FILE:LINE` for that line, and list it in your report. If it found a real secret, tell the user to revoke it: removing it from the file does not undo the exposure.

The script finds known patterns only. Read the built files yourself for private details it can't recognise.

Done when: the script prints `ok` and you have read what will ship.

## 4. Try it

Follow [references/trying.md](references/trying.md): validate, install from a local folder, run a skill from the installed copy, and run `claude plugin eval` against a no-plugin baseline. Try every tool the plugin claims to support. Remove the trial installs afterwards.

Report a tool you couldn't try as untested, never as working.

Done when: you have a pass or fail, with the tool's version, for each tool the plugin claims.

## 5. Report, and stop at the gate

Tell the user what is in the plugin, its version, the check and trial results per tool, what wasn't tested, and where the folder is.

Publishing means anything that lets others get it: committing or pushing a marketplace file, tagging a release, submitting to a directory, uploading. Do none of it until the user gives a go for that exact action. Ask in one line: "Go or no-go: 'go' means I <action> to <place>, visible to <whom>." One go covers one action. Being asked to "package", "share" or "get it ready" is not that go.

Done when: the user has the report, and nothing left the computer without a go.

<!-- GENERATED by scripts/generate_adapters.py from skills/make-plugin/SKILL.md. Edit the canonical file and regenerate; edits here are overwritten. -->
