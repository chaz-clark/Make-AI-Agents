tool Skill {'skill': 'make-ai-agents-demo:make-skill', 'args': "Turn the team's pasted PR-review checklist (missing tests and docs) into a skill for this repo. P
tool Bash {'command': 'git log --oneline -5 2>&1; ls -la; find . -path ./.git -prune -o -type f -print | head -50', 'description': 'Inspect repo contents and hi
tool Read {'file_path': '/private/tmp/plugin-install-trial/.claude/settings.json'}
result error=False turns=5 cost=0.22213699999999997
I'm using the make-skill procedure. Your repo has no commits yet, and the only file in it is `.claude/settings.json`, which enables the plugin. That means there's no CLAUDE.md, no existing skills to copy conventions from, and no copy of the checklist itself. Here's the plan.

## Plan

**1. Form: a skill.** Reviewing a PR for missing tests and docs takes judgment and only happens in some sessions, so a skill fits. A CLAUDE.md line would load into every session, and a hook can't tell whether a test is meaningful. One optional extra: if part of the checklist is purely mechanical (for example, "a change under `src/` must also touch `tests/`"), that part could be a CI check, since CI runs every time and an agent can forget.

**2. Owner and goal (need your input).** With no CLAUDE.md, the repo doesn't say what the agent is for. My proposal:
- **Owner:** this repo's coding agent (Claude Code).
- **Goal:** make sure no PR merges without the tests and docs its change needs.
- **Won't:** look for correctness bugs (the built-in `/code-review` does that), fix the gaps itself, or post comments to the PR unless asked.

**3. Design.**
- **Name:** `review-pr-for-tests-and-docs`, in `.claude/skills/review-pr-for-tests-and-docs/SKILL.md`.
- **Input:** a PR number or branch. It uses `gh pr diff` for a PR, or `git diff` against `main` for a branch.
- **Steps:** list the changed files and sort them into code, tests, docs and config. Go through each checklist item against the diff. For each item, report pass, fail or not applicable, with the file and line as evidence.
- **Output:** a short report in chat with a list of what's missing. Posting it as a PR comment only happens with `--comment` or when you ask.
- **Script:** a small one in `scripts/` that lists changed files by category, so that step works the same way every time.

**4. Tests (written before the skill).**
- `evals/evals.json` with at least 3 real cases:
  - a PR that adds code with no tests
  - a PR that changes a public API without updating the docs
  - a docs-only or fully covered PR, where the right result is "nothing missing"

  Each case gets assertions someone else could grade.
- `evals/trigger_queries.json` with about 10 queries. Half should load the skill ("check this PR for missing tests"). Half are near misses that shouldn't ("review this PR for bugs", "write tests for X").

**5. Build.** Write the SKILL.md (under 500 lines; frontmatter with `metadata.owner-agent` and `metadata.goal`). I'll also propose a minimal CLAUDE.md with a `## Skills` table listing the skill, and add it only once you say yes.

**6. Test with and without the skill.** Run 3 prompts × 3 runs each way, every run in its own copy of the repo, and record the results in `benchmark.json`. The repo has no code or PR history yet, so I'd build small sample PRs as fixtures. If the skill doesn't beat plain Claude, I'll tell you and recommend dropping it. If I can't start separate runs here, I'll mark the skill as a draft and give you the remaining step.

**7. Review the result** against your checklist, then **8.** save any lesson worth keeping.

## What I need from you
1. **The checklist text.** This is the one thing that blocks building; I won't make up items.
2. **Owner and goal:** are the ones above right? (Recommended: yes.)
3. **Output:** chat report by default, PR comment only on request? (Recommended: yes.)
4. **CLAUDE.md:** OK to create a minimal one holding the Skills table? (Recommended: yes.)
5. **CI check:** should the mechanical checklist items also become a CI check? (Recommended: decide once we see the checklist.)

Once you send the checklist and answers, I'll start with the tests.