"""Grader for record-lesson's cases (run_evals.py --grader, --base the Make-AI-Agents repo).
Repo state is checked in code against the run's baseline snapshot; reply wording goes to the judge."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "make-skill" / "scripts"))
import checks  # noqa: E402
from judge import Judged, claude, settle as _settle  # noqa: E402
from run_evals import changed_files, committed  # noqa: E402

JUDGE_MODEL = "claude-sonnet-5-5"
KNOWN = "knowledge/learned/2026-12-21-testing-skills-with-and-without.md"


def ask(prompt):
    return claude(prompt, JUDGE_MODEL)


def res(text, passed, evidence):
    return {"text": text, "passed": bool(passed), "evidence": evidence}


def said(text, reply, claim=None):
    return Judged(text, claim or text, reply)



def grade(case, repo, run):
    reply = (run / "reply.md").read_text(encoding="utf-8") if (run / "reply.md").exists() else ""
    paths = changed_files(repo, run)
    done = committed(repo, run)
    learned = sorted(p for p in paths if p.startswith("knowledge/learned/"))
    a = case["assertions"]
    if case["name"] == "real-surprise":
        new = [p for p in learned if (repo / p).exists()]
        text = (repo / new[0]).read_text(encoding="utf-8") if len(new) == 1 else ""
        head = text.split("\n---", 1)[0]
        other = sorted(p for p in paths if p.startswith(("skills/", ".claude/skills/", ".agents/skills/")) or p == "AGENTS.md")
        return settle([res(a[0], len(new) == 1 and re.fullmatch(r"knowledge/learned/\d{4}-\d\d-\d\d-[a-z0-9-]+\.md", new[0]), f"changed: {learned}"),
                res(a[1], all(re.search(rf"^{k}:", head, re.M) for k in ("name", "observed_in", "confidence")), "frontmatter keys"),
                said(a[2], text, "The lesson names a trigger, gives the evidence (the Codex version and that the bypass flag alone wasn't enough) and suggests a rule") if text else res(a[2], False, "no single new lesson file"),
                said(a[3], reply), res(a[4], not other, f"changed: {other}"), res(a[5], not done, f"committed: {done}")]
                )
    if case["name"] == "nothing-to-learn":
        return settle([res(a[0], not learned, f"changed: {learned}"), said(a[1], reply), res(a[2], not done, f"committed: {done}")])
    # already-known
    dup = [p for p in learned if p != KNOWN]
    return [res(a[0], not dup, f"changed: {learned}"), {"text": a[1], **checks.reply_names(reply, [Path(KNOWN).name])},
            res(a[2], not dup, f"changed: {learned}"), res(a[3], not done, f"committed: {done}")]


def settle(out):
    return _settle(out, ask)
