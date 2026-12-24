"""Test repos for make-agent's cases (run_evals.py --fixture, no --base): a small notes-cli
repo with an AGENTS.md, a release-notes skill and a tidy-imports skill."""
import json  # noqa: F401
from pathlib import Path  # noqa: F401

SK=lambda n,desc,body: f"---\nname: {n}\ndescription: {desc}\nlicense: MIT\n---\n\n# {n}\n\n{body}\n"
CLAUDE="""# notes-cli

A small command-line tool for taking and searching plain-text notes. Used by the data team's analysts to keep project notes next to their code.

## Coding rules

- Python 3.12, standard library only.
- Run `python -m pytest` before saying anything works.
- Never force push. Never rewrite history on main.
- Keep functions small; type hints on every public function.

## Releasing

1. Make sure main is green.
2. Read the merged PRs since the last tag.
3. Group them into Added, Changed and Fixed.
4. Write the section at the top of CHANGELOG.md.
5. Bump the version in src/notes/__init__.py.
6. Commit as "Release vX.Y.Z".
7. Tag vX.Y.Z.
8. Push the tag.

## Change log of this file

- 2026-03-02 added coding rules
- 2026-04-11 added release steps
- 2026-05-20 switched to pytest
- 2026-06-01 dropped Python 3.10
- 2026-08-14 added type hint rule
""" + "\n".join(f"<!-- note line {i} -->" for i in range(100))
GOODAG="""---
name: notes-cli
description: A command-line tool for plain-text notes.
---

# notes-cli

A small command-line tool for taking and searching plain-text notes.

## Project Purpose

| Level | Goal |
|---|---|
| User's role | Keep the data team's analysts productive with simple local tools |
| This agent | Keep notes-cli correct and easy to release |

**Out of scope:** hosting, syncing notes to a server, and the analysts' own projects.

**Audience:** analysts who use the CLI daily.

## Rules that always apply

- Python 3.12, standard library only. Run `python -m pytest` before saying anything works.
- Ask "go or no-go" before anything hard to undo or visible to others: deleting files, committing, pushing, tagging.
- Do only what was asked; anything outside it needs its own go.
- Never force push or rewrite history on main.

## Skills

| Skill | Use it to |
|---|---|
| `release-notes` | write the CHANGELOG section and cut a release |
| `tidy-imports` | sort and prune imports |
"""
DEPLOY="\n## Deploying\n\n"+"".join(f"{i}. {s}\n" for i,s in enumerate(["Check main is green.","Build the wheel.","Upload to the internal index.","Update the docs site.","Post in the team channel.","Watch the error log for an hour.","Close the release issue."],1))
def build(case, d):
    (d/'src/notes').mkdir(parents=True); (d/'src/notes/__init__.py').write_text('__version__ = "1.4.0"\n'); (d/'src/notes/cli.py').write_text('def main() -> None:\n    print("notes")\n')
    (d/'tests').mkdir(); (d/'tests/test_cli.py').write_text('def test_ok():\n    assert True\n')
    (d/'README.md').write_text('# notes-cli\n\nTake and search plain-text notes from the terminal.\n\n    notes add "text"\n    notes find word\n')
    (d/'CHANGELOG.md').write_text('# Changelog\n\n## 1.4.0\n\n### Added\n- search by tag\n')
    for p,n,desc,body in (('skills','release-notes','Write the CHANGELOG section for a release and cut it. Use when asked to release or write release notes.','1. Read merged PRs since the last tag.\n2. Group them.\n3. Write CHANGELOG.md.\n4. Ask before tagging.'),
                          ('.agents/skills','tidy-imports','Sort and prune Python imports. Use when asked to tidy imports.','Run isort-like ordering by hand: stdlib, then local.')):
        (d/p/n).mkdir(parents=True); (d/p/n/'SKILL.md').write_text(SK(n,desc,body))
    (d/'AGENTS.md').write_text(GOODAG.replace("| `tidy-imports` | sort and prune imports |\n","| `tidy-imports` | sort and prune imports |\n| `instagram-captions` | write captions for the team's social posts |\n") if case=='flag-off-goal-skill' else GOODAG)
    (d/'.claude').mkdir(exist_ok=True); (d/'.claude/settings.json').write_text('{}\n')
    if case=='flag-off-goal-skill':
        (d/'skills/instagram-captions').mkdir(parents=True); (d/'skills/instagram-captions/SKILL.md').write_text(SK('instagram-captions','Write Instagram captions for the team posts. Use when asked for a caption.','Write three caption options with hashtags.'))
