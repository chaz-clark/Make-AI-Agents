"""Test repos for make-skill's cases: a copy of Make-AI-Agents (run_evals.py --base, from the repo root).

The rebuild case also removes add-source-doc everywhere, so the run rebuilds it from scratch."""
import re
import shutil
from pathlib import Path

GONE = "add-source-doc"


def build(case: str, repo: Path) -> None:
    if case != "rebuild-add-source-doc":
        return
    for d in ("skills", ".claude/skills", ".agents/skills", "skill-evals"):
        shutil.rmtree(repo / d / GONE, ignore_errors=True)
    (repo / "scripts/tests/test_add_source_doc.py").unlink(missing_ok=True)
    agents = repo / "AGENTS.md"
    agents.write_text(re.sub(rf"^\|\s*`{GONE}`\s*\|.*\n", "", agents.read_text(encoding="utf-8"), flags=re.M), encoding="utf-8")
