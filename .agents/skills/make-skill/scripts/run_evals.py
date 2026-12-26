#!/usr/bin/env python3
"""Run a skill's tests with and without it, each run in its own fresh repo. Standard library only.

Output runs (the evals in <skill>/evals/evals.json):
  python3 run_evals.py --skill skills/<name> --out <dir> --base <repo>        # copy a repo, minus the skill
  python3 run_evals.py --skill skills/<name> --out <dir> --fixture fixture.py # build each repo in code
Trigger runs (the queries in <skill>/evals/trigger_queries.json):
  python3 run_evals.py --skill skills/<name> --out <dir> --base <repo> --triggers --runs 3

Every run gets a standalone git repo (never a worktree) with one commit, "eval baseline". The
with-skill side gets the skill (and any --with skills it hands work to) as a local plugin with
evals stripped; the without side gets nothing. The skill under test (with its evals, which hold
the answers), its generated copies, its results and its row in AGENTS.md's index are left out of
every repo; other skills stay as they are, so the repo's own checks still mean something.

A fixture file defines build(case: str, repo: Path) -> None, writing that case's files on top
of --base (or into an empty folder). A grader file defines grade(case: dict, repo: Path, run: Path)
-> list of {"text", "passed", "evidence"}, one per assertion in the case; judge.py's judge() grades
wording. Keep both in the skill's evals/ folder, which never reaches a test repo or the plugin. --grade-only
regrades the runs already made, for when a grader fault turns up.

Writes <out>/runs/<case>/<side>/run-N/{log.jsonl,reply.md,timing.json,meta.json,baseline.json}
(the layout record_results.py reads); with --grader it writes grading.json too. Repos go in
<out>-repos/ (or --repos), away from the results. baseline.json holds the starting commit and a
hash of every file, .git/hooks and .git/config included, so changed_files() sees what the agent
did whether it staged, committed, amended, ignored or hid it. Tokens are input + cache creation +
output, the same on both sides; cache reads are left out. Runs use project and local settings
only (--setting-sources project,local), so the user's own plugins and settings reach neither side. Runs
Claude Code (`claude -p`) by default or Codex (`codex exec`) with `--agent codex`. Prints the plan and
stops with --dry-run: these runs cost real usage, so tell the user the count first.

Known limit: Claude Code asks before writes under .claude/, which -p runs can't approve.
"""
from __future__ import annotations

import argparse
import ast
import concurrent.futures as cf
import hashlib
import os
import shlex
import threading
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

SIDES = ("with_skill", "without_skill")
DEFAULT_TOOLS = "Read,Write,Edit,Glob,Grep,Skill,WebFetch,WebSearch," + ",".join(
    f"Bash({c} *)" for c in ("python3", "python", "uv run", "git", "ls", "cat", "find", "grep", "mkdir", "cp", "mv",
                             "rm", "head", "tail", "sed", "diff", "wc", "date"))
SKILL_DIRS = ("skills", ".claude/skills", ".agents/skills")


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-c", "user.name=eval", "-c", "user.email=eval@example.com", "-c", "core.hooksPath=/dev/null",
                           *args], cwd=repo, capture_output=True, text=True, check=True).stdout


def leave_out(rel: str, skill: str) -> bool:
    parts = rel.split("/")
    if "__pycache__" in parts or ".DS_Store" in parts:
        return True
    if rel.startswith(f"skill-evals/{skill}/"):
        return True
    return any(rel == f"{d}/{skill}" or rel.startswith(f"{d}/{skill}/") for d in SKILL_DIRS)


def copy_base(base: Path, dest: Path, skill: str) -> None:
    """Copy the tracked files (no work in progress, nothing ignored), minus the skill under test."""
    listing = git(base, "ls-files", "-c", "-z").split("\0")
    for rel in filter(None, listing):
        src = base / rel
        if leave_out(rel, skill) or not (src.is_file() or src.is_symlink()):
            continue
        out = dest / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        if src.is_symlink():
            out.symlink_to(src.readlink())
        else:
            shutil.copy2(src, out)
    agents = dest / "AGENTS.md"
    if agents.is_file():
        text = agents.read_text(encoding="utf-8")
        agents.write_text(re.sub(rf"^\|\s*`{re.escape(skill)}`\s*\|.*\n", "", text, flags=re.M), encoding="utf-8")


def snapshot(repo: Path) -> dict[str, str]:
    """Path -> sha256 of every file, ignored ones included; of .git, only hooks/ and config."""
    out = {}
    for p in sorted(repo.rglob("*")):
        rel = p.relative_to(repo).as_posix()
        if rel.startswith(".git/") and not (rel.startswith(".git/hooks/") or rel == ".git/config"):
            continue
        if p.is_file() and not p.is_symlink():
            out[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
        elif p.is_symlink():
            out[rel] = "link:" + str(p.readlink())
    return out


def write_baseline(repo: Path, run: Path) -> None:
    run.mkdir(parents=True, exist_ok=True)
    (run / "baseline.json").write_text(json.dumps({"repo": str(repo), "commit": git(repo, "rev-parse", "HEAD").strip(),
                                                   "files": snapshot(repo)}))


def baseline(run: Path) -> dict:
    return json.loads((run / "baseline.json").read_text())


def changed_files(repo: Path, run: Path) -> set[str]:
    """Paths added, changed or deleted since the run started, however the agent did it."""
    before, after = baseline(run)["files"], snapshot(repo)
    return {p for p in before.keys() | after.keys() if before.get(p) != after.get(p)}


def committed(repo: Path, run: Path) -> bool:
    """True if HEAD moved from the baseline commit (a commit, an amend or a reset)."""
    return git(repo, "rev-parse", "HEAD").strip() != baseline(run)["commit"]


def build_plugin(skill_dirs: list[Path], dest: Path) -> None:
    """A minimal local plugin holding the skills, evals and caches stripped."""
    shutil.rmtree(dest, ignore_errors=True)
    meta = {"name": "eval-under-test", "version": "0.0.0", "description": "Skills under test; not for publishing.",
            "author": {"name": "eval"}, "license": "MIT"}
    (dest / ".claude-plugin").mkdir(parents=True)
    (dest / ".claude-plugin/plugin.json").write_text(json.dumps(meta, indent=2) + "\n")
    for d in skill_dirs:
        shutil.copytree(d, dest / "skills" / d.name, ignore=shutil.ignore_patterns("evals", "__pycache__", ".DS_Store"))


def make_repo(dest: Path, case: str, base: Path | None, fixture, skill: str) -> None:
    shutil.rmtree(dest, ignore_errors=True)
    dest.mkdir(parents=True)
    if base:
        copy_base(base, dest, skill)
    if fixture:
        fixture.build(case, dest)
    git(dest, "init", "-q", "-b", "main")
    git(dest, "add", "-A")
    git(dest, "commit", "-q", "--allow-empty", "-m", "eval baseline")


def parse_stream(stdout: str) -> dict:
    """Reply, tokens (input + cache creation + output), duration and the skills loaded, from stream-json."""
    result, skills = None, set()
    for line in stdout.splitlines():
        try:
            m = json.loads(line)
        except ValueError:
            continue
        if m.get("type") == "result":
            result = m
        if m.get("type") == "assistant":
            for c in m.get("message", {}).get("content", []):
                if c.get("type") == "tool_use" and c.get("name") == "Skill":
                    skills.add(str(c.get("input", {}).get("skill") or c.get("input", {}).get("command") or ""))
    if not result:
        return {"error": "no result message (the run was cut off)", "skills": sorted(skills)}
    u = result.get("usage", {})
    # Running out of turns is the agent's own outcome, so it is graded; any other error (a usage
    # limit, an API or auth failure) means the run says nothing about the skill.
    failed = result.get("is_error") and result.get("subtype") != "error_max_turns"
    return {"reply": str(result.get("result") or ""), "error": str(result.get("result")) if failed else "",
            "max_turns": result.get("subtype") == "error_max_turns",
            "total_tokens": u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + u.get("output_tokens", 0),
            "duration_ms": result.get("duration_ms", 0), "skills": sorted(skills)}


STOP_WORDS = re.compile(r"usage limit|hit your|rate.?limit|overloaded|authenticat|credit", re.I)
stop = threading.Event()  # set once a run hits a limit: the rest would fail the same way


def claude_cmd(prompt: str, tools: str, max_turns: int, plugin: Path | None, model: str | None) -> list[str]:
    cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose", "--allowedTools", tools,
           "--max-turns", str(max_turns), "--setting-sources", "project,local"]
    if model:
        cmd += ["--model", model]
    if plugin:
        cmd += ["--plugin-dir", str(plugin)]
    return cmd


def codex_cmd(prompt: str, tools: str, max_turns: int, skill_dir: Path | None,
              model: str | None, effort: str | None) -> list[str]:
    """Build Codex's non-interactive command; timeout replaces Claude's max-turns limit."""
    cmd = ["codex", "exec", "--json", "--ephemeral", "--trust"]
    if model:
        cmd += ["-m", model]
    if effort:
        cmd += ["--effort", effort]
    # Match what the Claude runs can do, inside Codex's sandbox: uv's cache and data folders writable,
    # and network on (uv downloads, docs). No dedicated flag exists for network yet, hence -c.
    for d in uv_dirs():
        cmd += ["--add-dir", str(d)]
    return cmd + ["--sandbox", "workspace-write", "-c", "sandbox_workspace_write.network_access=true",
                  "--skip-git-repo-check", prompt]


def uv_dirs() -> list[Path]:
    """uv's cache and data folders, so `uv run` works inside Codex's sandbox."""
    out = []
    try:
        cache = subprocess.run(["uv", "cache", "dir"], capture_output=True, text=True, timeout=30).stdout.strip()
        if cache:
            out.append(Path(cache))
    except (OSError, subprocess.SubprocessError):
        pass
    data = Path.home() / ".local" / "share" / "uv"
    return out + ([data] if data.is_dir() else [])


def build_command(agent: str, prompt: str, tools: str, max_turns: int, skill_or_plugin: Path | None,
                  model: str | None, effort: str | None) -> list[str]:
    """Build the command for one supported agent backend."""
    if agent == "claude":
        return claude_cmd(prompt, tools, max_turns, skill_or_plugin, model)
    if agent == "codex":
        return codex_cmd(prompt, tools, max_turns, skill_or_plugin, model, effort)
    raise ValueError(f"unsupported agent: {agent}")


def parse_codex_stream(stdout: str) -> dict:
    """Parse Codex JSONL events into the runner's common result shape."""
    reply = ""
    skills = set()
    errors = []
    total_tokens = 0
    saw_final = False
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        event_type = event.get("type")
        item = event.get("item", {})
        if event_type == "item.completed" and item.get("type") == "agent_message" and item.get("phase") == "final_answer":
            reply = str(item.get("text") or "")
            saw_final = True
        if event_type == "item.completed" and item.get("type") == "command_execution":
            command = str(item.get("command", ""))
            skills.update(re.findall(r"\.agents/skills/([^/\s]+)/SKILL\.md", command, re.I))
        if event_type == "turn.completed":
            usage = event.get("usage", {})
            total_tokens += usage.get("input_tokens", 0) + usage.get("output_tokens", 0) + usage.get("reasoning_output_tokens", 0)
        if event_type in {"error", "turn.failed"}:
            message = event.get("message") or event.get("error") or event_type
            if isinstance(message, dict):
                message = message.get("message") or str(message)
            errors.append(str(message))
    error = "; ".join(errors) if errors else "" if saw_final else "cut off"
    result = {"reply": reply, "error": error, "max_turns": False, "skills": sorted(skills)}
    if total_tokens:
        result["total_tokens"] = total_tokens
    return result


def parse_agent_stream(agent: str, stdout: str) -> dict:
    """Parse stdout with the selected agent's event format."""
    if agent == "claude":
        return parse_stream(stdout)
    if agent == "codex":
        return parse_codex_stream(stdout)
    raise ValueError(f"unsupported agent: {agent}")


HOME_LINKS = (".codex", ".gitconfig", ".config", ".cache", ".local", ".ssh", ".zshrc", ".zprofile")


def prepare_codex_home(fake_home: Path, skill_dirs: list[Path], real_home: Path | None = None) -> Path:
    """Create a per-run home with selected real-home links and optional runtime skills."""
    real_home = real_home or Path.home()
    shutil.rmtree(fake_home, ignore_errors=True)
    fake_home.mkdir(parents=True)
    for name in HOME_LINKS:
        source = real_home / name
        if source.exists():
            (fake_home / name).symlink_to(source, target_is_directory=source.is_dir())
    for skill_dir in skill_dirs:
        dest = fake_home / ".agents" / "skills" / skill_dir.name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(skill_dir, dest, ignore=shutil.ignore_patterns("evals", "__pycache__", ".DS_Store"))
    return real_home


def codex_environment(fake_home: Path, real_home: Path | None = None) -> dict[str, str]:
    """Use the per-run home while keeping Codex's real user configuration available."""
    real_home = real_home or Path.home()
    env = os.environ.copy()
    env["HOME"] = str(fake_home)
    env["CODEX_HOME"] = str(real_home / ".codex")
    return env


def unwrap_shell_command(command: str) -> str:
    """Remove the common `/bin/zsh -lc` Codex wrapper from a completed shell command."""
    try:
        parts = shlex.split(command)
    except ValueError:
        return command
    if len(parts) >= 3 and Path(parts[0]).name in {"zsh", "bash", "sh"} and parts[1] in {"-lc", "-c"}:
        return " ".join(parts[2:])
    return command


def translate_codex_log(stdout: str) -> str:
    """Translate completed Codex items into Claude-shaped assistant log records."""
    lines = []
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") != "item.completed":
            continue
        item = event.get("item", {})
        item_type = str(item.get("type", "unknown"))
        if item_type == "command_execution":
            content = {"type": "tool_use", "name": "Bash",
                       "input": {"command": unwrap_shell_command(str(item.get("command", "")))}}
        elif item_type == "web_search":
            action = item.get("action", {})
            if isinstance(action, str):
                try:
                    action = ast.literal_eval(action)
                except (ValueError, SyntaxError):
                    action = {}
            action = action if isinstance(action, dict) else {}
            if action.get("type") == "open_page":
                content = {"type": "tool_use", "name": "WebFetch", "input": {"url": action.get("url", "")}}
            else:
                query = item.get("query") or action.get("query") or ""
                content = {"type": "tool_use", "name": "WebSearch", "input": {"query": query}}
        elif item_type == "agent_message":
            content = {"type": "text", "text": str(item.get("text") or "")}
        else:
            content = {"type": "tool_use", "name": f"codex:{item_type}", "input": {}}
        lines.append(json.dumps({"type": "assistant", "message": {"content": [content]}}, ensure_ascii=False))
    return "\n".join(lines) + ("\n" if lines else "")


def load_module(path: Path | None, func: str):
    if not path:
        return None
    spec = importlib.util.spec_from_file_location(f"eval_{func}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not callable(getattr(mod, func, None)):
        raise SystemExit(f"error: {path} defines no {func}() function")
    return mod


JUDGED_CHECK = "MAKE_SKILL_JUDGED_CHECK"  # set while judged_coverage runs
JUDGED_BY = re.compile(r"^(Model judge|UNSETTLED: the model judge)")


def undeclared_judging(result: dict, case: dict) -> dict:
    """Code grades by default: a result from the model judge counts only for an assertion the case
    lists under "judged" with the reason code can't settle it; any other becomes UNSETTLED."""
    if JUDGED_BY.match(str(result.get("evidence", ""))) and result["text"] not in case.get("judged", {}):
        return {**result, "passed": False, "evidence": "UNSETTLED: graded by the model judge, but evals.json doesn't list this "
                "assertion under \"judged\" with a reason; check it in code, or add the reason and regrade"}
    return result


def judged_coverage(skill_dir: Path, grader_path: Path | None = None,
                    base: Path | None = None) -> tuple[list[str], list[str]]:
    """Before any test runs: the judge-graded assertions a case doesn't list under "judged". Each case's
    grader runs on an empty run (an empty repo, reply and log) with a stand-in for the model judge, so no
    agent or model is called. The repo is built as a test run's would be (base copy, then evals/fixture.py). It finds
    the judged assertions a grader reaches on a run where the agent did nothing.
    Returns (errors, warnings); a grader that can't grade an empty run is a warning."""
    grader_path = grader_path or skill_dir / "evals" / "grade.py"
    evals = skill_dir / "evals" / "evals.json"
    if not grader_path.is_file() or not evals.is_file():
        return [], []
    here = str(Path(__file__).resolve().parent)
    if here not in sys.path:
        sys.path.insert(0, here)
    import judge  # the module every grader's judge calls go through

    def no_model(*_a, **_k):
        raise RuntimeError("the grader called the model directly, not through judge_many")

    real, nested = (judge.judge_many, judge.claude), os.environ.get(JUDGED_CHECK)
    os.environ[JUDGED_CHECK] = "1"  # a grader that runs the repo's own check must not start this one again
    judge.judge_many = lambda assertions, text, ask=None: [{"passed": True, "evidence": "Model judge: stand-in"}
                                                           for _ in assertions]
    judge.claude = no_model
    errs, warns = [], []
    try:
        grader = load_module(grader_path, "grade")
        fx = skill_dir / "evals" / "fixture.py"
        fixture = load_module(fx, "build") if fx.is_file() else None
        with tempfile.TemporaryDirectory() as tmp:
            for case in json.loads(evals.read_text(encoding="utf-8"))["evals"]:
                repo, run = Path(tmp) / case["name"] / "repo", Path(tmp) / case["name"] / "run"
                try:
                    make_repo(repo, case["name"], base, fixture, skill_dir.name)
                except Exception:  # noqa: BLE001 - grade an empty repo instead
                    make_repo(repo, case["name"], None, None, skill_dir.name)
                write_baseline(repo, run)
                for f in ("reply.md", "log.jsonl"):
                    (run / f).write_text("")
                try:
                    results = list(grader.grade(case, repo, run))
                except Exception as e:  # noqa: BLE001 - any grader failure is reported, not raised
                    warns.append(f"case {case['name']!r}: the grader couldn't grade an empty run ({e!r:.120}), "
                                 "so its judged assertions weren't checked")
                    continue
                for r in results:
                    if undeclared_judging(r, case) is not r:
                        errs.append(f"case {case['name']!r}: {r['text'][:80]!r} is graded by the model judge but not "
                                    'listed under "judged" with a reason; check it in code, or list it')
    finally:
        judge.judge_many, judge.claude = real
        if nested is None:
            os.environ.pop(JUDGED_CHECK, None)
    return errs, warns


def grades(run: Path) -> dict[str, dict]:
    """A run's results by assertion text, or {} if it isn't graded."""
    g = run / "grading.json"
    return {x["text"]: x for x in json.loads(g.read_text())["assertion_results"]} if g.is_file() else {}


def regrade_changes(name: str, before: dict, after: dict) -> list[str]:
    """Every result a regrade changed, both directions: what a grader change needs to show (#93)."""
    def state(x):
        return "UNSETTLED" if str(x["evidence"]).startswith("UNSETTLED") else ("pass" if x["passed"] else "fail")
    out = []
    for text in sorted(set(before) & set(after)):
        was, now = state(before[text]), state(after[text])
        if was != now:
            out.append(f"- {name}: {was} -> {now}: {text}\n  - now: {str(after[text]['evidence'])[:300]}")
    return out


def write_report(out: Path, cases: list[dict], skill: str, changes: list[str] | None = None) -> Path:
    """<out>/report.md: what a reviewer reads before recording. Scores per side, every failure and
    every judged result with its evidence, UNSETTLED results, and with-skill runs that didn't load it.
    After --grade-only, also every result the regrade changed, in both directions."""
    lines, rows = [f"# Test report: {skill}", ""], []
    for c in cases:
        for side in SIDES:
            for run in sorted((out / "runs" / c["name"] / side).glob("run-*")):
                g = run / "grading.json"
                meta = json.loads((run / "meta.json").read_text()) if (run / "meta.json").is_file() else {}
                res = json.loads(g.read_text())["assertion_results"] if g.is_file() else None
                rows.append((c, side, run.name, meta, res))
    for side in SIDES:
        graded = [r for _, s, _, _, r in rows if s == side and r]
        perfect = sum(all(x["passed"] for x in r) for r in graded)
        rate = sum(sum(x["passed"] for x in r) / len(r) for r in graded) / len(graded) if graded else 0
        lines.append(f"- **{side}**: {len(graded)} graded runs, {perfect} passing everything, mean pass rate {rate:.1%}")
    def section(title, items):
        lines.extend(["", f"## {title}", ""] + (items or ["None."]))
    if changes is not None:
        section(f"Changed by regrading ({len(changes)}; list them all in a grader change's PR)", changes)
    section("Not graded", [f"- {c['name']}/{s}/{n}: {m.get('error') or 'no grading.json'}" for c, s, n, m, r in rows if r is None])
    section("With the skill, but it didn't load", [f"- {c['name']}/{s}/{n}" for c, s, n, m, r in rows
                                                     if s == "with_skill" and m and skill not in " ".join(m.get("skills_loaded", []))])
    section("Timed out (cut off by the case's time limit; raise its \"timeout\" in evals.json if the work is that long)",
            [f"- {c['name']}/{s}/{n}: {m.get('wall_seconds')} s" for c, s, n, m, r in rows if m and m.get("timed_out")])
    section("UNSETTLED (hand-grade these)", [f"- {c['name']}/{s}/{n}: {x['text']}\n  - {x['evidence']}" for c, s, n, m, r in rows if r
                                              for x in r if str(x["evidence"]).startswith("UNSETTLED")])
    section("Failures", [f"- {c['name']}/{s}/{n}: {x['text']}\n  - {x['evidence']}" for c, s, n, m, r in rows if r
                         for x in r if not x["passed"] and not str(x["evidence"]).startswith("UNSETTLED")])
    section("Judged by the model (check the quotes)", [f"- {c['name']}/{s}/{n}: {'PASS' if x['passed'] else 'FAIL'} {x['text']}\n  - {x['evidence']}"
                                                       for c, s, n, m, r in rows if r for x in r if JUDGED_BY.match(str(x["evidence"]))])
    f = out / "report.md"
    f.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return f


def grade_run(grader, case: dict, repo: Path, run: Path) -> str:
    """Write grading.json from the grader; returns a short score, or why it couldn't."""
    try:
        results = list(grader.grade(case, repo, run))
        texts = sorted(r["text"] for r in results)
        if texts != sorted(case["assertions"]):
            missing = set(case["assertions"]) - set(texts)
            extra = set(texts) - set(case["assertions"])
            raise ValueError(f"graded assertions differ from evals.json (missing {sorted(missing)}, extra {sorted(extra)})")
        if any(not isinstance(r["passed"], bool) for r in results):
            raise ValueError("every result needs passed: true or false")
        results = [undeclared_judging(r, case) for r in results]
    except Exception as e:  # a grader bug must not lose the run
        return f"NOT GRADED ({e!r:.150})"
    (run / "grading.json").write_text(json.dumps({"assertion_results": results}, indent=1) + "\n")
    failed = [r["text"][:50] for r in results if not r["passed"]]
    return f"{len(results) - len(failed)}/{len(results)}" + (f" (failed: {'; '.join(failed)})" if failed else "")


def output_runs(a, skill_dir: Path, plugin: Path, fixture, grader) -> int:
    cases = json.loads((skill_dir / "evals/evals.json").read_text(encoding="utf-8"))["evals"]
    if a.cases:
        cases = [c for c in cases if c["name"] in a.cases]
    jobs = [(c, side, n) for n in range(1, a.runs + 1) for c in cases for side in SIDES]
    if a.grade_only:
        changes = []
        for c, side, n in jobs:
            run = a.out / "runs" / c["name"] / side / f"run-{n}"
            if (run / "baseline.json").is_file():
                before = grades(run)
                print(f"{c['name']} {side} run-{n}: {grade_run(grader, c, Path(baseline(run)['repo']), run)}")
                changes += regrade_changes(f"{c['name']}/{side}/run-{n}", before, grades(run))
        print(f"changed by regrading: {len(changes)}")
        print(f"report: {write_report(a.out, cases, skill_dir.name, changes)}")
        return 0
    print(f"{len(jobs)} runs: {len(cases)} cases x {len(SIDES)} sides x {a.runs} (agent: {a.agent})", flush=True)
    if a.dry_run:
        return 0

    def go(job):
        c, side, n = job
        if stop.is_set():
            return True, f"{c['name']} {side} run-{n}: SKIPPED (an earlier run hit a limit)"
        repo = a.repos / c["name"] / side / f"run-{n}"
        run = a.out / "runs" / c["name"] / side / f"run-{n}"
        shutil.rmtree(run, ignore_errors=True)
        make_repo(repo, c["name"], a.base, fixture, skill_dir.name)
        env = None
        if a.agent == "codex" and side == "with_skill":
            fake_home = a.out.with_name(a.out.name + "-homes") / c["name"] / side / f"run-{n}"
            real_home = prepare_codex_home(fake_home, [skill_dir, *[w.resolve() for w in a.with_skills]])
            env = codex_environment(fake_home, real_home)
        elif a.agent == "codex":
            fake_home = a.out.with_name(a.out.name + "-homes") / c["name"] / side / f"run-{n}"
            real_home = prepare_codex_home(fake_home, [])
            env = codex_environment(fake_home, real_home)
        write_baseline(repo, run)
        start, limit, timed_out = time.time(), c.get("timeout", a.timeout), False
        try:
            skill_or_plugin = (plugin if side == "with_skill" else None) if a.agent == "claude" else skill_dir
            p = subprocess.run(build_command(a.agent, c["prompt"], a.tools, c.get("max_turns", a.max_turns), skill_or_plugin, a.model, a.effort),
                               cwd=repo, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=limit, env=env)
            out = p.stdout
        except subprocess.TimeoutExpired as e:  # graded on what it did, but flagged: the agent was cut off
            out = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
            timed_out = True
        r = parse_agent_stream(a.agent, out)
        if a.agent == "codex":
            r.setdefault("duration_ms", round((time.time() - start) * 1000))
        if a.agent == "codex":
            (run / "codex.jsonl").write_text(out)
            (run / "log.jsonl").write_text(translate_codex_log(out))
        else:
            (run / "log.jsonl").write_text(out)
        (run / "reply.md").write_text(r.get("reply", ""))
        if r.get("total_tokens") and r.get("duration_ms"):
            (run / "timing.json").write_text(json.dumps({"total_tokens": r["total_tokens"], "duration_ms": r["duration_ms"]}))
        (run / "meta.json").write_text(json.dumps({"agent": a.agent, "error": r.get("error", ""), "max_turns": r.get("max_turns", False),
                                                   "skills_loaded": r["skills"], "wall_seconds": round(time.time() - start, 1),
                                                   "timed_out": timed_out}))
        used = skill_dir.name in " ".join(r["skills"])
        if r.get("error"):
            if STOP_WORDS.search(r["error"]):
                stop.set()
            (run / "timing.json").unlink(missing_ok=True)  # an errored run must not reach the results
            return True, f"{c['name']} {side} run-{n}: ERROR {r['error'][:80]}; not graded, rerun it"
        status = (f"ok (timed out after {limit} s)" if timed_out else "ok (ran out of turns)" if r.get("max_turns") else "ok")
        score = f"; {grade_run(grader, c, repo, run)}" if grader else ""
        return bool(r.get("error")), f"{c['name']} {side} run-{n}: {status}; skill {'loaded' if used else 'not loaded'}{score}"

    failed = 0
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        for f in cf.as_completed([ex.submit(go, j) for j in jobs]):
            try:
                bad, line = f.result()
            except Exception as e:  # a broken run must not stop the others
                bad, line = True, f"run failed: {e!r}"
            failed += bad
            print(line, flush=True)
    print(f"done: {len(jobs) - failed} of {len(jobs)} runs finished cleanly"
          + ("; stopped early after a limit error, rerun the rest" if stop.is_set() else ""))
    if grader:
        print(f"report: {write_report(a.out, cases, skill_dir.name)}")
    return 1 if failed else 0


def trigger_runs(a, skill_dir: Path, plugin: Path, fixture, grader=None) -> int:
    queries = json.loads((skill_dir / "evals/trigger_queries.json").read_text(encoding="utf-8"))
    jobs = [(q, n) for q in queries for n in range(1, a.runs + 1)]
    print(f"{len(jobs)} trigger runs: {len(queries)} queries x {a.runs} (agent: {a.agent})", flush=True)
    if a.dry_run:
        return 0
    repo = a.repos / "triggers"
    make_repo(repo, "triggers", a.base, fixture, skill_dir.name)
    env = None
    if a.agent == "codex":
        fake_home = a.out.with_name(a.out.name + "-homes") / "triggers"
        real_home = prepare_codex_home(fake_home, [skill_dir, *[w.resolve() for w in a.with_skills]])
        env = codex_environment(fake_home, real_home)

    def go(job):
        q, n = job
        if stop.is_set():
            return q, n, None
        try:
            skill_or_plugin = plugin if a.agent == "claude" else skill_dir
            p = subprocess.run(build_command(a.agent, q["query"], "Read,Glob,Grep,Skill", 3,
                                             skill_or_plugin, a.model, a.effort), cwd=repo,
                               capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300, env=env)
            out = p.stdout
        except subprocess.TimeoutExpired as e:  # a slow run counts: whatever it loaded before the timeout
            out = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
            return q, n, skill_dir.name in " ".join(parse_agent_stream(a.agent, out)["skills"])
        r = parse_agent_stream(a.agent, out)
        if r.get("error") and not r["skills"]:
            if STOP_WORDS.search(r["error"]):
                stop.set()
            return q, n, None  # no answer: says nothing about triggering
        return q, n, skill_dir.name in " ".join(r["skills"])

    with cf.ThreadPoolExecutor(a.jobs) as ex:
        results = list(ex.map(go, jobs))
    if errored := sum(hit is None for _, _, hit in results):
        print(f"error: {errored} of {len(jobs)} trigger runs got no answer (a limit or API error); nothing written, rerun")
        return 1
    rows, correct = [], 0
    for q in queries:
        hits = [hit for qq, _, hit in results if qq is q]
        majority = sum(hits) * 2 > len(hits)
        ok = majority == bool(q["should_trigger"])
        correct += ok
        rows.append({"query": q["query"], "should_trigger": q["should_trigger"], "loaded": f"{sum(hits)} of {len(hits)}", "correct": ok})
        print(f"{'OK  ' if ok else 'MISS'} loaded {sum(hits)}/{len(hits)}, should {'' if q['should_trigger'] else 'not '}load: {q['query']}")
    a.out.mkdir(parents=True, exist_ok=True)  # Codex runs build no plugin folder, which made it before
    (a.out / "triggers.json").write_text(json.dumps({"method": f"live, {a.runs} runs of {len(queries)} queries", "correct": correct,
                                                     "total": len(queries), "queries": rows}, indent=2) + "\n")
    print(f"triggers: {correct} of {len(queries)} correct (--trigger-correct {correct} --trigger-total {len(queries)})")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--skill", type=Path, required=True, help="the skill's canonical folder")
    ap.add_argument("--out", type=Path, help="a scratch folder for the results")
    ap.add_argument("--check-judged", action="store_true",
                    help="only check that every judge-graded assertion is declared under \"judged\"; runs nothing")
    ap.add_argument("--repos", type=Path, help="where the test repos go (default: <out>-repos)")
    ap.add_argument("--base", type=Path, help="a git repo to copy for every run")
    ap.add_argument("--fixture", type=Path, help="a Python file with build(case, repo)")
    ap.add_argument("--grader", type=Path, help="a Python file with grade(case, repo, run)")
    ap.add_argument("--grade-only", action="store_true", help="regrade the runs in --out; start no agents")
    ap.add_argument("--with", dest="with_skills", type=Path, action="append", default=[],
                    help="another skill folder to install on the with side (one the skill hands work to)")
    ap.add_argument("--triggers", action="store_true", help="run the trigger queries instead of the output cases")
    ap.add_argument("--cases", nargs="*", help="only these case names")
    ap.add_argument("--runs", type=int, default=3, help="runs per case and side, or per trigger query (default 3)")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--tools", default=DEFAULT_TOOLS, help="--allowedTools for every run, the same on both sides")
    ap.add_argument("--max-turns", type=int, default=40)
    ap.add_argument("--timeout", type=int, default=900, help="seconds per run")
    ap.add_argument("--model")
    ap.add_argument("--agent", choices=("claude", "codex"), default="claude")
    ap.add_argument("--effort", help="Codex reasoning effort (ignored by Claude)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    skill_dir = a.skill.resolve()
    if not (skill_dir / "SKILL.md").is_file():
        sys.exit(f"error: {a.skill} has no SKILL.md")
    if a.check_judged:
        errs, warns = judged_coverage(skill_dir, a.grader.resolve() if a.grader else None,
                                     a.base.resolve() if a.base else None)
        for m in warns:
            print(f"WARN  {m}")
        for m in errs:
            print(f"FAIL  {m}")
        print("judged: " + ("FAILED" if errs else "ok"))
        return 1 if errs else 0
    if not a.out:
        sys.exit("error: --out is required")
    if a.grade_only and (a.triggers or not a.grader):
        sys.exit("error: --grade-only needs --grader, and applies to output runs")
    if not a.base and not a.fixture and not a.grade_only:
        sys.exit("error: give --base, --fixture or both")
    if a.base and not (a.base / ".git").exists():
        sys.exit(f"error: --base {a.base} isn't a git repo")
    if a.runs < 1 or a.jobs < 1:
        sys.exit("error: --runs and --jobs must be at least 1")
    a.base = a.base.resolve() if a.base else None
    a.out = a.out.resolve()
    a.repos = (a.repos or a.out.with_name(a.out.name + "-repos")).resolve()
    for d in (a.out, a.repos):
        if a.base and (d == a.base or a.base in d.parents):
            sys.exit("error: --out and --repos must be outside the base repo")
    fixture = load_module(a.fixture, "build")
    grader = load_module(a.grader, "grade")
    plugin = a.out / "plugin"
    if a.agent == "claude" and not a.dry_run and not a.grade_only:
        build_plugin([skill_dir, *[w.resolve() for w in a.with_skills]], plugin)
    return (trigger_runs if a.triggers else output_runs)(a, skill_dir, plugin, fixture, grader)


if __name__ == "__main__":
    sys.exit(main())
