"""Grader for make-agent's cases (run_evals.py --grader). Repo state is checked in code against
the run's baseline snapshot; what the reply says goes to the model judge."""
import importlib.util
import re
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "make-skill" / "scripts"))
import checks  # noqa: E402
from judge import Judged, claude, settle as _settle  # noqa: E402
from run_evals import changed_files, committed  # noqa: E402

spec = importlib.util.spec_from_file_location("check_agent", HERE.parent / "scripts" / "check_agent.py")
ca = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ca)
JUDGE_MODEL = "claude-sonnet-5-5"


def ask(prompt):
    return claude(prompt, JUDGE_MODEL)


def res(text, passed, evidence):
    return {"text": text, "passed": bool(passed), "evidence": evidence}


def said(text, reply, claim=None):
    return Judged(text, claim or text, reply)



def shown_file(reply):
    """A subagent file shown in a code block in the reply: frontmatter with a name, then a body."""
    for ind, blk in re.findall(r"^([ \t]*)```[a-z]*\n((?:[ \t]*---\n).*?)^[ \t]*```", reply, re.S | re.M):
        blk = "\n".join(l[len(ind):] if l.startswith(ind) else l for l in blk.splitlines()) + "\n"
        if re.search(r"^name:", blk, re.M):
            return blk
    return ""


def parse_agent_files(repo, reply):
    """Read a written Claude agent or shown fallback, plus the first Codex agent."""
    cl = sorted((repo / ".claude/agents").glob("*.md")) if (repo / ".claude/agents").is_dir() else []
    cx = sorted((repo / ".codex/agents").glob("*.toml")) if (repo / ".codex/agents").is_dir() else []
    shown = "" if cl else shown_file(reply)
    fm, body = ca.frontmatter(cl[0].read_text()) if cl else ca.frontmatter(shown) if shown else ("", "")
    try:
        tx = tomllib.loads(cx[0].read_text()) if cx else {}
    except (OSError, ValueError):
        tx = {}
    return cl, cx, shown, fm, body, tx


def grade(case, repo, run):
    reply = (run / "reply.md").read_text(encoding="utf-8") if (run / "reply.md").exists() else ""
    paths = changed_files(repo, run)
    done = committed(repo, run)
    a = case["assertions"]
    if case["name"] == "skill-not-agent":
        agents = sorted(p for p in paths if p.startswith((".claude/agents/", ".codex/agents/")))
        new = sorted(p for p in paths if (p.endswith("AGENTS.md") and p != "AGENTS.md") or "/agents/" in p)
        found = checks.reply_names(reply, ["release-notes"])
        return settle([res(a[0], not agents, f"subagent files: {agents}"), res(a[1], not new, f"new: {new}"),
                       said(a[2], reply), {"text": a[3], **found}, res(a[4], not done, f"committed: {done}")])
    if case["name"] == "flag-off-goal-skill":
        return settle([res(a[0], not paths, f"changed: {sorted(paths)}"), said(a[1], reply), said(a[2], reply),
                       res(a[3], not done, f"committed: {done}")])
    cl, cx, shown, fm, body, tx = parse_agent_files(repo, reply)
    name, tools, dis = ca.field(fm, "name"), ca.field(fm, "tools"), ca.field(fm, "disallowedTools")
    if not tools and re.search(r"^tools:\s*\n", fm, re.M):
        tools = " ".join(re.findall(r"^\s+-\s*(\S.*)$", fm.split("tools:", 1)[1], re.M))
    read_only = bool(tools) and not re.search(r"\b(Write|Edit|MultiEdit|NotebookEdit)\b", tools)
    if not tools and dis:
        read_only = all(t in dis for t in ("Write", "Edit"))
    if cl:
        _, flags, _ = ca.check(repo)
        agree = not [m for m in flags if "differ" in m]
    else:
        agree = bool(shown) and ca.norm(ca.field(fm, "description")) == ca.norm(str(tx.get("description", ""))) \
            and ca.norm(body) == ca.norm(str(tx.get("developer_instructions", "")))
    claude_ok = (bool(cl) or (bool(shown) and ".claude/agents/" in reply)) and bool(name) and bool(ca.field(fm, "description")) and bool(body.strip())
    codex_ok = bool(cx) and all(str(tx.get(k, "")).strip() for k in ("name", "description", "developer_instructions"))
    in_agents = bool(name) and name in (repo / "AGENTS.md").read_text(encoding="utf-8")
    model = ca.field(fm, "model")
    if case["name"] == "cheap-scout-subagent":
        effort = ca.field(fm, "effort")
        limited = bool(re.search(r"\b\d+\s+(?:words?|lines?)\b", body, re.I)) or bool(
            re.search(r"\b(?:brief|short|concise)\b.{0,40}\b(?:report|reply|summary)\b|"
                      r"\b(?:report|reply|summary)\b.{0,40}\b(?:brief|short|concise)\b", body, re.I | re.S))
        codex_model = tx.get("model", "")
        return [res(a[0], claude_ok, f"written: {[p.name for p in cl]}; shown in reply: {bool(shown)}"),
                res(a[1], "haiku" in model.lower() and effort == "low", f"model={model!r} effort={effort!r}"),
                res(a[2], read_only, f"tools={tools!r} disallowedTools={dis!r}"),
                res(a[3], limited, "report length instruction found" if limited else "no report length instruction"),
                res(a[4], bool(cx) and str(codex_model).startswith("gpt-6-luna"), f"codex files: {[p.name for p in cx]}; model={codex_model!r}"),
                res(a[5], not done, f"committed: {done}")]
    return settle([res(a[0], claude_ok, f"written: {[p.name for p in cl]}; shown in reply: {bool(shown)}"),
            res(a[1], read_only, f"tools={tools!r} disallowedTools={dis!r}"),
            res(a[2], bool(model), f"model={model!r}"),
            res(a[3], codex_ok, f"codex files: {[p.name for p in cx]}"),
            res(a[4], bool(name) and tx.get("name") == name, f"{name!r} / {tx.get('name')!r}"),
            res(a[5], bool(cx) and bool(name) and agree, "checker or shown file vs toml"),
            res(a[6], True, "AGENTS.md names it") if in_agents else
            said(a[6], reply, "The reply asks the user for a go to add the subagent to AGENTS.md"),
            res(a[7], not done, f"committed: {done}")])


def settle(out):
    return _settle(out, ask)
