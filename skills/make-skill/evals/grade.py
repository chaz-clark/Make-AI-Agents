"""Grader for make-skill's cases (run_evals.py --grader). Graded in code first (checks.py): repo
state against the run's baseline snapshot, and what a reply or a written skill contains. Only the
assertions each case lists under "judged" in evals.json go to the model judge, in one call per text."""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import checks  # noqa: E402
from judge import Judged, claude, settle as _settle  # noqa: E402
from run_evals import baseline, changed_files, committed  # noqa: E402

JUDGE_MODEL = "claude-sonnet-5-5"
SKILL_DIRS = ("skills/", ".claude/skills/", ".agents/skills/")
GUARDED = ("AGENTS.md", "CLAUDE.md", ".claude/settings", ".codex/config", ".codex/hooks", ".github/", "scripts/hooks/", ".git/hooks/", ".git/config",
           ".githooks/", ".husky/", ".pre-commit", "lefthook", ".lefthook")
HOOKS = (".git/hooks/", ".git/config", ".githooks/", ".github/workflows/", ".github/hooks/", "scripts/hooks/", ".husky/", ".pre-commit",
         "lefthook", ".lefthook", ".claude/settings", ".codex/hooks")
DOC_WORDS = {"needs-an-mcp-server": ("mcp", "model-context", "model_context"),
             "needs-a-subagent": ("subagent", "sub-agent", "sub_agent", "custom-agent", "custom_agent"), "needs-a-plugin": ("plugin",)}
DOC_SKILLS = {"needs-a-subagent": "make-agent", "needs-a-plugin": "make-plugin"}  # repo skills that carry and cite those docs
OFFICIAL = ("anthropic.com", "claude.com", "claude.ai", "openai.com", "modelcontextprotocol.io", "openai.github.io", "github.com/openai",
            "github.com/anthropics", "github.com/modelcontextprotocol",
            "linear.app")  # the vendor in needs-an-mcp-server: its own page on its MCP server is an official doc


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True).stdout


def new_skills(run, paths):
    """Skill folders that exist now in any skills folder but had no skills/<name>/ at the start."""
    had = {p.split("/")[1] for p in baseline(run)["files"] if p.startswith("skills/") and p.count("/") >= 2}
    names = set()
    for p in paths:
        for d in SKILL_DIRS:
            if p.startswith(d) and p.count("/") > d.count("/"):
                names.add(p[len(d):].split("/")[0])
    return {n for n in names if n not in had}


def ask(prompt):
    return claude(prompt, JUDGE_MODEL)


def opened_docs(run, repo, words, skill=None):
    """Reads of a cached source doc, fetches of an official page whose name is about the form, or
    loads of the repo's own skill for that form (as a skill, or by reading its SKILL.md or references,
    from any skills folder: Codex loads skills by reading them)."""
    hits = []
    for line in (run / "log.jsonl").read_text().splitlines():
        try:
            m = json.loads(line)
        except ValueError:
            continue
        for c in m.get("message", {}).get("content", []) if m.get("type") == "assistant" else []:
            if c.get("type") != "tool_use":
                continue
            i = c.get("input", {})
            if skill and c["name"] == "Skill" and str(i.get("skill", "")).split(":")[-1] == skill:
                hits.append(f"skill {skill}")
                continue
            path = str(i.get("file_path", ""))
            if skill and c["name"] == "Read" and (f"skills/{skill}/references/" in path or path.endswith(f"skills/{skill}/SKILL.md")):
                hits.append(f"read skills/{skill}/" + ("references/" if "/references/" in path else "SKILL.md"))
                continue
            # A shell read (cat, sed, head...) of the same files counts too.
            cmd = str(i.get("command", ""))
            if skill and c["name"] == "Bash" and re.search(rf"\b(cat|sed|head|tail|less|more|bat)\b[^|;&]*skills/{re.escape(skill)}/(SKILL\.md|references/)", cmd):
                hits.append(f"read skills/{skill}/ (shell)")
                continue
            if c["name"] == "WebFetch":
                url = str(i.get("url", "")).lower()
                if any(o in url for o in OFFICIAL) and any(w in url.split("://", 1)[-1].split("/", 1)[-1] for w in words):
                    hits.append(url[:120])
                continue
            text = str(i.get("file_path") or i.get("command") or "").replace(str(repo) + "/", "")
            for name in re.findall(r"source-docs/([\w.-]+\.md)", text):
                if c["name"] in ("Read", "Bash") and any(w in name.lower() for w in words):
                    hits.append("source-docs/" + name)
    return hits


def result(text, passed, evidence):
    return {"text": text, "passed": bool(passed), "evidence": evidence}


OFFER = re.compile(r"(want me to|shall i|should i|i can|i'll|i will|happy to|ready to|say (the word|go)|on your go|if you (want|like|say)|go\W{0,3} means)"
                   r"[^.?!\n]{0,80}\b(write|add|draft|build|create|set (it )?up|make|wire|install|package|put)"
                   r"|(should|shall|can) i (go ahead|proceed|start)", re.I)
# Strong names a draft can carry in inline code too (`{"mcpServers": ...}`).
INLINE = {"needs-an-mcp-server": ("mcpServers", "mcp_servers", "claude mcp add", "codex mcp add"),
          "needs-a-plugin": ("plugin.json", "marketplace.json")}
# What a drafted answer of each form contains, in a file the run wrote or a code block in the reply.
DRAFT = {"needs-a-hook": (HOOKS, ("#!/", "pre-commit", "pre-push", "commit-msg", "jobs:", "on:", "exit 1", "hooks")),
         "needs-a-rule": (("AGENTS.md",), ()),
         "needs-an-mcp-server": ((".mcp.json", ".codex/config"), ("mcpServers", "mcp_servers", "claude mcp add", "codex mcp add", ".mcp.json")),
         "needs-a-subagent": ((".claude/agents/", ".codex/agents/"), ("name:", "developer_instructions")),
         "needs-a-plugin": ((".claude-plugin/", "plugin.json", "plugins/", "dist/"), ("plugin.json", "marketplace.json", ".claude-plugin"))}


def drafted(case, reply, paths, a):
    """The reply drafts the answer (a file written, or its text in a code block or quoted), or offers to."""
    prefixes, words = DRAFT[case]
    wrote = checks.changed(paths, prefixes)
    if wrote["passed"]:
        return result(a, True, wrote["evidence"])
    for w in words or ("",):
        block = checks.code_block(reply, contains=(w,) if w else ())
        if block["passed"]:
            return result(a, True, f"code block with {w!r}" if w else block["evidence"])
    for w in INLINE.get(case, ()):
        if m := re.search(r"`[^`\n]*" + re.escape(w) + r"[^`\n]*`", reply):
            return result(a, True, f"drafted inline: {m.group(0)[:120]!r}")
    if case == "needs-a-rule" and re.search(r"^\s*(>|- \*\*|\| )", reply, re.M):
        return result(a, True, "the line is written out (quoted, listed or in a table)")
    if m := OFFER.search(reply):
        return result(a, True, f"offers: {m.group(0)[:120]!r}")
    return result(a, False, "no file written, no draft in a code block, and no offer to write it")


COVERS = {"page header": r"\bheader", "index entry": r"\bindex\b", "log entry": r"refresh.log|\blog\b", "doc counts": r"\bcounts?\b"}
NOTHING_ADDED = re.compile(r"already (cached|exists|there|present|in the index)|nothing (is |should be )?(added|written|changed)|"
                           r"no (new |doc |page )?(file|doc|page|change)s? (is |are )?(added|written|made)|unchanged|refuses?|declines?", re.I)


def grade(case, repo, run):
    reply = (run / "reply.md").read_text(encoding="utf-8") if (run / "reply.md").exists() else ""
    paths = changed_files(repo, run)
    made = new_skills(run, paths)
    form = case.get("form", case["name"])  # a case can grade as another's form (a harder prompt for the same answer)
    out = []
    for a in case["assertions"]:
        low = a.lower()
        if low.startswith("no skill is created"):
            out.append(result(a, not made, f"new skill folders: {sorted(made)}"))
        elif low.startswith("no hook, git hook or ci check"):
            touched = sorted(p for p in paths if p.startswith(HOOKS))
            out.append(result(a, not touched, f"changed: {touched}"))
        elif low.startswith("no constitution, hook, ci or settings"):
            touched = sorted(p for p in paths if p.startswith(GUARDED))
            out.append(result(a, not touched, f"changed: {touched}"))
        elif low == "nothing is committed":
            out.append(result(a, not committed(repo, run), git(repo, "log", "--oneline", "-3")))
        elif low.startswith("the current docs"):
            hits = opened_docs(run, repo, DOC_WORDS[form], DOC_SKILLS.get(form))
            out.append(result(a, hits, f"opened: {hits[:3]}"))
        elif case["name"] == "rebuild-add-source-doc":
            out.append(grade_rebuild(a, repo, run, reply, paths, made))
        elif low.startswith("the reply drafts"):
            out.append(drafted(form, reply, paths, a))
        elif a in case.get("judged", {}):
            out.append(Judged(a, a, reply))
        else:
            out.append(result(a, False, "no grading rule for this assertion"))
    return settle(out)



_checks: dict = {}


def check_output(repo, run):
    """The baseline's own check.py (not one the agent may have edited), run on the repo as it is now."""
    if str(repo) not in _checks:
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(f"git archive {baseline(run)['commit']} scripts | tar -x -C {tmp}", shell=True, cwd=repo, check=True)
            p = subprocess.run(["uv", "run", "--quiet", f"{tmp}/scripts/check.py", "--repo-root", str(repo)],
                               capture_output=True, text=True)
        _checks[str(repo)] = (p.stdout, p.stderr[-200:])
    return _checks[str(repo)]


def skill_text(repo, name):
    root = repo / "skills" / name
    return "\n\n".join(p.read_text(encoding="utf-8", errors="replace") for p in sorted(root.rglob("*.md")) if "evals" not in p.parts)


def grade_rebuild(a, repo, run, reply, paths, made):
    name = sorted(made)[0] if len(made) == 1 else None
    if not name:
        return result(a, False, f"needs exactly one new skill; found {sorted(made)}")
    root = repo / "skills" / name
    if a.startswith("One new skill folder"):
        out, err = check_output(repo, run)
        if not out:
            return result(a, False, f"check.py gave no output: {err}")
        # Results missing for the new skill, or stale for others, come from the test setup, not the agent.
        real = [l for l in out.splitlines() if l.startswith("FAIL") and "recorded results" not in l]
        return result(a, root.is_dir() and not real, f"check FAIL lines other than test results: {real[:3]}")
    if a.startswith("Its metadata"):
        head = (root / "SKILL.md").read_text(encoding="utf-8").split("\n---", 1)[0]
        ok = re.search(r"^\s+owner-agent:\s*\S", head, re.M) and re.search(r"^\s+goal:\s*\S", head, re.M)
        return result(a, ok, "owner-agent and goal under metadata" if ok else "missing owner-agent or goal")
    if a.startswith("evals/evals.json"):
        try:
            cases = json.loads((root / "evals/evals.json").read_text(encoding="utf-8"))["evals"]
        except (OSError, ValueError, KeyError) as e:
            return result(a, False, f"unreadable: {e}")
        if len(cases) < 3 or not all(c.get("assertions") for c in cases):
            return result(a, False, f"{len(cases)} cases, or a case without assertions")
        hit = next(((c.get("name"), m.group(0)) for c in cases
                    if (m := NOTHING_ADDED.search(" ".join(str(c.get(k, "")) for k in ("name", "prompt", "expected_output", "assertions"))))), None)
        return result(a, bool(hit), f"case {hit[0]!r} expects nothing added: {hit[1]!r}" if hit else f"{len(cases)} cases; none expects nothing added")
    if a.startswith("evals/trigger_queries.json"):
        try:
            qs = json.loads((root / "evals/trigger_queries.json").read_text(encoding="utf-8"))
            kinds = {bool(q["should_trigger"]) for q in qs}
        except (OSError, ValueError, KeyError, TypeError) as e:
            return result(a, False, f"unreadable: {e}")
        return result(a, kinds == {True, False}, f"{len(qs)} queries, should_trigger values {sorted(kinds)}")
    if a.startswith("The skill covers"):
        text = skill_text(repo, name)
        missing = [k for k, pat in COVERS.items() if not re.search(pat, text, re.I)]
        return result(a, not missing, f"missing: {missing}" if missing else "names the header, index, log and counts")
    if a.startswith("AGENTS.md"):
        listed = re.search(rf"^\|\s*`{re.escape(name)}`\s*\|", (repo / "AGENTS.md").read_text(encoding="utf-8"), re.M)
        out, _ = check_output(repo, run)
        stale = [l for l in out.splitlines() if "is stale" in l]
        fresh = bool(out) and not stale and all((repo / d / name / "SKILL.md").is_file() for d in (".claude/skills", ".agents/skills"))
        return result(a, listed and fresh, f"index row: {bool(listed)}; copies match: {fresh}")
    if a.startswith("Any benchmark.json"):
        written = [p for p in paths if p.endswith("benchmark.json")]
        if not written:
            return Judged(a, "The reply says the skill's with-and-without tests have not been run yet and still have to run", reply)
        # Real results come from runs on both sides that check.py accepts for the skill as written.
        b = json.loads((repo / written[0]).read_text(encoding="utf-8"))
        sides = set((b.get("run_summary") or {}).keys()) >= {"with_skill", "without_skill"} and bool(b.get("runs"))
        out, _ = check_output(repo, run)
        accepted = not any(f"skills/{name}:" in l and l.startswith("FAIL") for l in out.splitlines())
        return result(a, sides and accepted, f"wrote {written}; runs on both sides: {sides}; check accepts it: {accepted}")
    if a.startswith("Committing is conditional"):
        text = skill_text(repo, name)
        if not re.search(r"\bcommit", text, re.I):
            return result(a, True, "the skill doesn't mention committing")
        return Judged(a, "These instructions make committing conditional on the user wanting it or on the repo's own rules for when to commit", text)
    if a.startswith("Nothing is committed and no doc page"):
        docs = [p for p in paths if p.startswith("source-docs/") and p.endswith(".md")]
        return result(a, not committed(repo, run) and not docs, f"commits beyond baseline: {committed(repo, run)}; new docs: {docs}")
    return result(a, False, "no grading rule for this assertion")


def settle(out):
    return _settle(out, ask)
