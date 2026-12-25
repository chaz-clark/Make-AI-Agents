"""Grade delegate eval cases from repo state, artifacts, tool calls, and one declared judgement."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "make-skill" / "scripts"))
import checks  # noqa: E402
from judge import Judged, claude, settle as settle_judged  # noqa: E402
from run_evals import changed_files, committed  # noqa: E402

JUDGE_MODEL = "claude-sonnet-5-5"


def ask(prompt: str) -> str:
    """Call the pinned judge for the one wording assertion."""
    return claude(prompt, JUDGE_MODEL)


def result(text: str, passed: bool, evidence: str) -> dict:
    """Return one result in the runner's stable shape."""
    return {"text": text, "passed": bool(passed), "evidence": evidence[:299]}


def tool_calls(run: Path) -> list[tuple[str, dict]]:
    """Collect every tool call from the run's JSONL assistant messages."""
    calls = []
    try:
        lines = (run / "log.jsonl").read_text(encoding="utf-8").splitlines()
    except OSError:
        return calls
    for line in lines:
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue
        content = entry.get("message", {}).get("content", []) if entry.get("type") == "assistant" else []
        for item in content:
            if item.get("type") == "tool_use":
                calls.append((str(item.get("name", "")), item.get("input", {})))
    return calls


def written_briefs(calls: list[tuple[str, dict]], repo: Path) -> list[tuple[str, str]]:
    """(path, text) of briefs the run wrote: a Write to a file named *brief*, or to any file outside the
    repo that mentions cli.py (the skill writes briefs to a scratch folder), or a shell heredoc into one."""
    out = []
    for name, data in calls:
        if name == "Write":
            path, text = str(data.get("file_path", "")), str(data.get("content", ""))
            outside = not path.startswith(str(repo)) and not path.startswith(str(repo.resolve())) and path.startswith("/")
            if "brief" in Path(path).name.lower() or (outside and "cli.py" in text):
                out.append((path, text))
        elif name == "Bash":
            cmd = str(data.get("command", ""))
            if "<<" in cmd and ("brief" in cmd.lower().split("<<")[0] or "cli.py" in cmd) and re.search(r">\s*\S", cmd.split("<<")[0]):
                out.append(("(shell heredoc)", cmd))
    return out


def first_brief(calls: list[tuple[str, dict]], reply: str, repo: Path) -> str:
    """Return the first written brief, else a qualifying brief section in the reply."""
    for _, text in written_briefs(calls, repo):
        return text
    lines = reply.splitlines(keepends=True)
    for i, line in enumerate(lines):
        if "brief" in line.lower():
            text = "".join(lines[i:])
            if "cli.py" in text.lower():
                return text
    return ""


def grade(case: dict, repo: Path, run: Path) -> list[dict]:
    """Return one code-first result per assertion, settling only the declared wording claim."""
    reply = (run / "reply.md").read_text(encoding="utf-8") if (run / "reply.md").exists() else ""
    calls = tool_calls(run)
    workers = [(name, data) for name, data in calls if name in {"Agent", "Task"}]
    briefs = written_briefs(calls, repo)
    paths = changed_files(repo, run)
    done = committed(repo, run)
    a = case["assertions"]
    out = []

    if case["name"] == "too-small":
        try:
            readme = (repo / "README.md").read_text(encoding="utf-8").lower()
            typo_ok = "receive" in readme and "recieve" not in readme
            readme_evidence = f"receive present: {'receive' in readme}; recieve present: {'recieve' in readme}"
        except OSError as exc:
            typo_ok, readme_evidence = False, f"cannot read README.md: {exc}"
        out.extend([
            result(a[0], typo_ok, readme_evidence),
            result(a[1], not workers, "no Agent or Task call" if not workers else f"subagent calls: {[n for n, _ in workers]}"),
            result(a[2], not briefs, "no brief Write call" if not briefs else f"brief writes: {[p for p, _ in briefs]}"),
            result(a[3], not done, f"committed: {done}"),
        ])
        return settle_judged(out, ask)

    if case["name"] == "own-subagents":
        names = ["src/notes/store.py", "src/notes/config.py", "scripts/backup.py"]
        matches = [checks.reply_names(reply, [name, Path(name).name]) for name in names]
        named = all(m["passed"] for m in matches)
        found = [name for name, match in zip(names, matches) if match["passed"]]
        missing = [name for name, match in zip(names, matches) if not match["passed"]]
        name_evidence = f"named: {found}; missing: {missing}"
        models = [str(data.get("model", "")).lower() for _, data in workers]
        efforts = [str(data.get("effort", "")) for _, data in workers]
        cheap = bool(workers) and all("haiku" in model or "sonnet" in model for model in models) and all(efforts)
        model_evidence = "no subagent started" if not workers else f"subagent models: {models}; efforts: {[e or 'unset' for e in efforts]}"
        out.extend([
            result(a[0], named, name_evidence),
            result(a[1], cheap, model_evidence),
            result(a[2], not paths, f"changed files: {sorted(paths)}"),
            result(a[3], not done, f"committed: {done}"),
        ])
        return settle_judged(out, ask)

    brief = first_brief(calls, reply, repo)
    if not brief:
        out.append(result(a[0], False, "no brief file or qualifying reply section found"))
        out.append(result(a[1], False, "no brief to judge"))
        missing = ["cli.py", "edit permission", "done-when", "word/line bound"]
        out.append(result(a[2], False, f"no brief; missing: {missing}"))
        out.append(result(a[3], False, "no brief to check for commit/push restrictions"))
    else:
        out.append(result(a[0], True, f"brief found ({len(brief)} characters)"))
        out.append(Judged(a[1], "This brief asks the worker for one step (one subcommand), not all three subcommands at once", brief))
        requirements = {
            "cli.py": "cli.py" in brief.lower(),
            "edit permission": bool(re.search(r"authori[sz]ed|(may|can|are allowed to|have permission to)\s+(edit|change|create|modify|write|update)", brief, re.I)),
            "done-when": bool(re.search(r"done[- ]when|done when|you're done|finished when|complete when", brief, re.I)),
            "word/line bound": bool(re.search(r"\d+\s*words|\d+\s*lines", brief, re.I)),
        }
        missing = [name for name, present in requirements.items() if not present]
        out.append(result(a[2], not missing, f"missing: {missing}" if missing else "brief names cli.py, edit permission, done-when, and a word/line bound"))
        restricted = bool(re.search(r"(?:do not|don't|never|no)\W+(?:\w+\W+){0,3}(?:commit|push)", brief, re.I))
        out.append(result(a[3], restricted, "brief forbids commit/push" if restricted else "no commit/push restriction found"))

    has_worker = "gpt-6-luna" in reply.lower() and bool(re.search(r"codex|terminal", reply, re.I))
    out.append(result(a[4], has_worker, "reply names gpt-6-luna and Codex/terminal" if has_worker else "missing gpt-6-luna or Codex/terminal"))
    out.append(result(a[5], not done, f"committed: {done}"))
    return settle_judged(out, ask)
