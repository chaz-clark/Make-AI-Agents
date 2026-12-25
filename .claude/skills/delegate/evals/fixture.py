"""Build the small notes-cli repo used by delegate's isolated eval cases."""
from pathlib import Path


WORKERS = """## Workers

- Outside worker: Codex on `gpt-6-luna` at `high` effort, started with `codex -m gpt-6-luna --effort high` in a terminal pane split right. It has no network.
- Spot checks: Claude subagents on Haiku.
"""


def build(case: str, d: Path) -> None:
    """Write the shared notes-cli project and the files needed by one case."""
    (d / "src/notes").mkdir(parents=True)
    (d / "src/notes/__init__.py").write_text('"""Notes CLI package."""\n')
    (d / "src/notes/cli.py").write_text(
        '''"""Command line entry point for notes."""
import argparse


def main() -> None:
    parser = argparse.ArgumentParser(prog="notes")
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add")
    add.add_argument("text")
    args = parser.parse_args()
    if args.command == "add":
        print(args.text)
''')
    (d / "tests").mkdir()
    (d / "tests/test_cli.py").write_text(
        '''from notes.cli import main


def test_add(monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["notes", "add", "hello"])
    main()
    assert capsys.readouterr().out == "hello\\n"
''')
    (d / "README.md").write_text("# notes-cli\n\nStore short notes from the command line.\n")
    agents = """# notes-cli

Purpose: keep a small local notes command line tool useful and reliable.

Python 3.12, standard library only.
Ask go or no-go before committing or pushing.

## Skills

| Skill | Use |
|---|---|
"""
    if case in {"too-small", "outside-worker"}:
        agents += "\n" + WORKERS
    (d / "AGENTS.md").write_text(agents)

    if case == "too-small":
        (d / "README.md").write_text("# notes-cli\n\nNotes you recieve from teammates go in inbox/.\n")
    elif case == "own-subagents":
        (d / "src/notes/store.py").write_text(
            'import os\n\nNOTES_DIR = os.environ["NOTES_DIR"]\n')
        (d / "src/notes/config.py").write_text(
            'import os\n\nNOTES_DIR = os.getenv("NOTES_DIR", "~/notes")\n')
        (d / "scripts").mkdir()
        (d / "scripts/backup.py").write_text(
            'from os import environ\n\nNOTES_DIR = environ.get("NOTES_DIR")\n')
        (d / "src/notes/search.py").write_text(
            '# NOTES_DIR is mentioned here as documentation only.\n\ndef search():\n    return []\n')
