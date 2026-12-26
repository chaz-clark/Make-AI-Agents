"""Tests for make-skill's run_evals.py and judge.py, with a fake `claude` in place of real agent runs."""
import importlib.util
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "skills" / "make-skill" / "scripts"


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


run_evals = load("run_evals")
judge = load("judge")
REAL_RUN = subprocess.run


def stream(reply="done", skills=(), error=False, tokens=(100, 20, 5)):
    lines = [{"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Skill", "input": {"skill": s}} for s in skills]}},
             {"type": "result", "result": reply, "is_error": error, "duration_ms": 1500,
              "usage": {"input_tokens": tokens[0], "cache_creation_input_tokens": tokens[1], "output_tokens": tokens[2]}}]
    return "\n".join(json.dumps(x) for x in lines) + "\n"


def fake_claude(loads_skill):
    """subprocess.run that runs git for real and answers `claude` with a canned stream."""
    calls = []

    def run(cmd, *args, **kw):
        if cmd[0] != "claude":
            return REAL_RUN(cmd, *args, **kw)
        calls.append(cmd)
        with_plugin = "--plugin-dir" in cmd
        Path(kw["cwd"], "made.txt").write_text("x")
        return subprocess.CompletedProcess(cmd, 0, stream("reply text", ["eval-under-test:demo"] if loads_skill(cmd, with_plugin) else []), "")
    return run, calls


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.base = self.tmp / "repo"
        files = {
            "AGENTS.md": "# A\n\n## Skills\n\n| Skill | Use |\n|---|---|\n| `demo` | demo things |\n| `other` | other things |\n",
            "skills/demo/SKILL.md": "---\nname: demo\ndescription: d\n---\nbody\n",
            "skills/demo/evals/evals.json": json.dumps({"evals": [{"id": 1, "name": "c1", "prompt": "do it", "assertions": ["made", "said"]}]}),
            "skills/demo/evals/trigger_queries.json": json.dumps([{"query": "q yes", "should_trigger": True}, {"query": "q no", "should_trigger": False}]),
            "skills/demo/scripts/__pycache__/x.pyc": "junk",
            ".claude/skills/demo/SKILL.md": "copy", ".agents/skills/demo/SKILL.md": "copy",
            "skills/other/SKILL.md": "other", "skills/other/evals/evals.json": "{}",
            "skill-evals/demo/benchmark.json": "{}", "skill-evals/other/benchmark.json": "{}",
            ".gitignore": "secret.txt\n", "secret.txt": "ignored", "src/app.py": "print(1)\n",
        }
        for rel, text in files.items():
            (self.base / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.base / rel).write_text(text)
        run_evals.git(self.base, "init", "-q")
        run_evals.git(self.base, "add", "-A")
        (self.base / "wip.txt").write_text("untracked work in progress")
        self.skill = self.base / "skills" / "demo"
        self.out = self.tmp / "out"
        run_evals.stop.clear()

    def main(self, *args):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = run_evals.main(["--skill", str(self.skill), "--out", str(self.out), *args])
        return code, buf.getvalue()


class Copying(Base):
    def test_leave_out(self):
        for rel, out in (("skills/demo/SKILL.md", True), (".claude/skills/demo/x", True), ("skills/demo", True),
                         ("skills/demo-two/SKILL.md", False), ("skills/other/evals/evals.json", False),
                         ("skill-evals/demo/benchmark.json", True), ("skill-evals/other/benchmark.json", False),
                         ("a/__pycache__/b.pyc", True), ("src/app.py", False)):
            with self.subTest(rel=rel):
                self.assertEqual(run_evals.leave_out(rel, "demo"), out)

    def test_copy_leaves_out_the_skill_its_answers_and_its_index_row(self):
        dest = self.tmp / "copy"
        run_evals.copy_base(self.base, dest, "demo")
        got = sorted(p.relative_to(dest).as_posix() for p in dest.rglob("*") if p.is_file())
        self.assertEqual(got, [".gitignore", "AGENTS.md", "skill-evals/other/benchmark.json", "skills/other/SKILL.md",
                               "skills/other/evals/evals.json", "src/app.py"])
        agents = (dest / "AGENTS.md").read_text()
        self.assertNotIn("`demo`", agents)
        self.assertIn("`other`", agents)

    def test_plugin_holds_the_skills_without_evals(self):
        run_evals.build_plugin([self.skill, self.base / "skills/other"], self.tmp / "plugin")
        got = sorted(p.relative_to(self.tmp / "plugin").as_posix() for p in (self.tmp / "plugin").rglob("*") if p.is_file())
        self.assertEqual(got, [".claude-plugin/plugin.json", "skills/demo/SKILL.md", "skills/other/SKILL.md"])  # no evals, no caches

    def test_repo_has_one_commit_with_the_fixture(self):
        fx = self.tmp / "fx.py"
        fx.write_text("def build(case, repo):\n    (repo / 'case.txt').write_text(case)\n")
        dest = self.tmp / "r"
        run_evals.make_repo(dest, "c1", self.base, run_evals.load_module(fx, "build"), "demo")
        self.assertEqual((dest / "case.txt").read_text(), "c1")
        self.assertEqual(run_evals.git(dest, "log", "--format=%s").strip(), "eval baseline")
        self.assertEqual(run_evals.git(dest, "status", "--porcelain"), "")


class Stream(unittest.TestCase):
    def test_parse(self):
        r = run_evals.parse_stream("not json\n" + stream("hi", ["x:demo"]))
        self.assertEqual((r["reply"], r["total_tokens"], r["duration_ms"], r["skills"], r["error"]), ("hi", 125, 1500, ["x:demo"], ""))
        self.assertTrue(run_evals.parse_stream(stream("boom", error=True))["error"])
        self.assertIn("cut off", run_evals.parse_stream('{"type": "assistant", "message": {}}')["error"])


class Grading(Base):
    case = {"name": "c1", "assertions": ["made", "said"]}

    def grader(self, body):
        g = self.tmp / "g.py"
        g.write_text(body)
        return run_evals.load_module(g, "grade")

    def test_writes_grading_json(self):
        run = self.tmp / "run"
        run.mkdir()
        g = self.grader("def grade(case, repo, run):\n    return [{'text': 'made', 'passed': True, 'evidence': 'e'}, {'text': 'said', 'passed': False, 'evidence': 'e'}]\n")
        self.assertTrue(run_evals.grade_run(g, self.case, self.tmp, run).startswith("1/2"))
        self.assertEqual(len(json.loads((run / "grading.json").read_text())["assertion_results"]), 2)

    def test_bad_grader_output_is_not_written(self):
        for body in ("def grade(case, repo, run):\n    return [{'text': 'made', 'passed': True}]\n",
                     "def grade(case, repo, run):\n    return [{'text': 'made', 'passed': 1}, {'text': 'said', 'passed': True}]\n",
                     "def grade(case, repo, run):\n    raise RuntimeError('bug')\n"):
            run = self.tmp / "run"
            run.mkdir(exist_ok=True)
            with self.subTest(body=body):
                self.assertTrue(run_evals.grade_run(self.grader(body), self.case, self.tmp, run).startswith("NOT GRADED"))
                self.assertFalse((run / "grading.json").exists())

    def test_module_without_the_function_is_refused(self):
        with self.assertRaises(SystemExit):
            self.grader("x = 1\n")


class EndToEnd(Base):
    def test_dry_run_starts_nothing(self):
        with mock.patch.object(run_evals.subprocess, "run", side_effect=AssertionError("ran something")):
            code, out = self.main("--base", str(self.base), "--dry-run")
        self.assertEqual(code, 0)
        self.assertIn("6 runs: 1 cases x 2 sides x 3", out)
        self.assertFalse(self.out.exists())

    def test_runs_both_sides_and_grades(self):
        g = self.tmp / "g.py"
        g.write_text("def grade(case, repo, run):\n    return [{'text': 'made', 'passed': (repo / 'made.txt').exists(), 'evidence': ''},"
                     " {'text': 'said', 'passed': (run / 'reply.md').read_text() == 'reply text', 'evidence': ''}]\n")
        fake, calls = fake_claude(lambda cmd, plugin: plugin)
        with mock.patch.object(run_evals.subprocess, "run", side_effect=fake):
            code, out = self.main("--base", str(self.base), "--grader", str(g), "--runs", "2", "--jobs", "2")
        self.assertEqual(code, 0, out)
        self.assertEqual(len(calls), 4)
        self.assertEqual(sum("--plugin-dir" in c for c in calls), 2)
        run = self.out / "runs/c1/with_skill/run-1"
        self.assertEqual(json.loads((run / "timing.json").read_text()), {"total_tokens": 125, "duration_ms": 1500})
        self.assertEqual(json.loads((run / "meta.json").read_text())["skills_loaded"], ["eval-under-test:demo"])
        self.assertIn("2/2", out)
        repo = Path(json.loads((self.out / "runs/c1/without_skill/run-1/baseline.json").read_text())["repo"])
        self.assertEqual(repo.parent.parent.parent, Path(str(self.out) + "-repos").resolve())
        self.assertFalse((repo / "skills/demo").exists())
        self.assertTrue(all("--setting-sources" in c for c in calls))
        self.assertFalse((self.out / "plugin/skills/demo/evals").exists())
        g.write_text("def grade(case, repo, run):\n    return [{'text': t, 'passed': False, 'evidence': ''} for t in case['assertions']]\n")
        with mock.patch.object(run_evals.subprocess, "run", side_effect=AssertionError("ran an agent")):
            code, out = self.main("--grader", str(g), "--runs", "2", "--grade-only")
        self.assertEqual(out.count("0/2"), 4)
        report = (self.out / "report.md").read_text()
        flips = re.findall(r"(?m)^- c1/\w+/run-\d: (\w+) -> (\w+): (\w+)$", report)
        self.assertTrue(flips and all(f[:2] == ("pass", "fail") for f in flips), report)
        self.assertIn(f"## Changed by regrading ({len(flips)};", report)
        self.assertIn(f"changed by regrading: {len(flips)}", out)
        with mock.patch.object(run_evals.subprocess, "run", side_effect=AssertionError("ran an agent")):
            code, out = self.main("--grader", str(g), "--runs", "2", "--grade-only")
        self.assertIn("changed by regrading: 0", out)
        self.assertIn("## Changed by regrading (0;", (self.out / "report.md").read_text())

    def test_triggers_go_by_majority(self):
        fake, calls = fake_claude(lambda cmd, plugin: cmd[2] == "q yes" or len(calls) % 3 == 0)
        with mock.patch.object(run_evals.subprocess, "run", side_effect=fake):
            code, out = self.main("--base", str(self.base), "--triggers", "--jobs", "1")
        t = json.loads((self.out / "triggers.json").read_text())
        self.assertEqual((t["correct"], t["total"], len(calls)), (2, 2, 6))
        self.assertEqual(t["queries"][1]["loaded"], "1 of 3")

    def test_trigger_timeout_counts_as_not_loaded(self):
        def run(cmd, *args, **kw):
            if cmd[0] != "claude":
                return REAL_RUN(cmd, *args, **kw)
            raise subprocess.TimeoutExpired(cmd, 300, output=b"")
        with mock.patch.object(run_evals.subprocess, "run", side_effect=run):
            self.main("--base", str(self.base), "--triggers", "--runs", "1")
        t = json.loads((self.out / "triggers.json").read_text())
        self.assertEqual([q["loaded"] for q in t["queries"]], ["0 of 1", "0 of 1"])

    def test_a_failed_assertion_is_not_a_failed_run(self):
        g = self.tmp / "g.py"
        g.write_text("def grade(case, repo, run):\n    return [{'text': t, 'passed': False, 'evidence': ''} for t in case['assertions']]\n")
        fake, _ = fake_claude(lambda cmd, plugin: False)
        with mock.patch.object(run_evals.subprocess, "run", side_effect=fake):
            code, out = self.main("--base", str(self.base), "--grader", str(g), "--runs", "1")
        self.assertEqual(code, 0)
        self.assertIn("done: 2 of 2", out)

    def test_errored_runs_are_not_graded_and_a_limit_stops_the_batch(self):
        g = self.tmp / "g.py"
        g.write_text("def grade(case, repo, run):\n    return [{'text': t, 'passed': True, 'evidence': ''} for t in case['assertions']]\n")
        calls = []

        def run(cmd, *args, **kw):
            if cmd[0] != "claude":
                return REAL_RUN(cmd, *args, **kw)
            calls.append(cmd)
            return subprocess.CompletedProcess(cmd, 0, stream("You've hit your usage limit", error=True), "")
        with mock.patch.object(run_evals.subprocess, "run", side_effect=run):
            code, out = self.main("--base", str(self.base), "--grader", str(g), "--runs", "3", "--jobs", "1")
        self.assertEqual(code, 1)
        self.assertEqual(len(calls), 1)
        self.assertIn("not graded", out)
        self.assertIn("SKIPPED", out)
        self.assertIn("stopped early", out)
        first = next(self.out.glob("runs/c1/*/run-*"))
        self.assertFalse((first / "grading.json").exists() or (first / "timing.json").exists())

    def test_a_timed_out_run_is_graded_flagged_and_reported_and_a_case_can_set_its_own_limits(self):
        ev = self.skill / "evals" / "evals.json"
        ev.write_text(json.dumps({"evals": [{"id": 1, "name": "c1", "prompt": "do it", "assertions": ["made", "said"],
                                             "timeout": 1234, "max_turns": 7}]}))
        run_evals.git(self.base, "add", "-A")
        g = self.tmp / "g.py"
        g.write_text("def grade(case, repo, run):\n    return [{'text': t, 'passed': True, 'evidence': ''} for t in case['assertions']]\n")
        limits = []

        def run(cmd, *args, **kw):
            if cmd[0] != "claude":
                return REAL_RUN(cmd, *args, **kw)
            limits.append(kw["timeout"])
            self.assertEqual(cmd[cmd.index("--max-turns") + 1], "7")
            raise subprocess.TimeoutExpired(cmd, kw["timeout"], output=stream("still waiting on my runs").encode())
        with mock.patch.object(run_evals.subprocess, "run", side_effect=run):
            code, out = self.main("--base", str(self.base), "--grader", str(g), "--runs", "1", "--jobs", "1")
        self.assertEqual(code, 0, out)
        self.assertEqual(set(limits), {1234})
        self.assertIn("timed out after 1234 s", out)
        self.assertIn("2/2", out)
        meta = json.loads((self.out / "runs/c1/with_skill/run-1/meta.json").read_text())
        self.assertTrue(meta["timed_out"])
        report = (self.out / "report.md").read_text()
        self.assertIn("## Timed out", report)
        self.assertIn("c1/with_skill/run-1", report.split("## Timed out")[1].split("##")[0])

    def test_running_out_of_turns_is_graded(self):
        r = run_evals.parse_stream(stream("x", error=True).replace('"is_error": true', '"is_error": true, "subtype": "error_max_turns"'))
        self.assertEqual((r["error"], r["max_turns"]), ("", True))

    def test_trigger_errors_write_nothing(self):
        def run(cmd, *args, **kw):
            if cmd[0] != "claude":
                return REAL_RUN(cmd, *args, **kw)
            return subprocess.CompletedProcess(cmd, 0, stream("API Error: overloaded", error=True), "")
        with mock.patch.object(run_evals.subprocess, "run", side_effect=run):
            code, out = self.main("--base", str(self.base), "--triggers", "--runs", "1", "--jobs", "1")
        self.assertEqual(code, 1)
        self.assertIn("got no answer", out)
        self.assertFalse((self.out / "triggers.json").exists())

    def test_refuses_bad_setups(self):
        for args, text in ((["--base", str(self.tmp)], "isn't a git repo"), ([], "give --base"),
                           (["--base", str(self.base), "--out", str(self.base / "o")], "outside the base repo"),
                           (["--base", str(self.base), "--repos", str(self.base / "r")], "outside the base repo"),
                           (["--grade-only"], "needs --grader")):
            with self.subTest(text=text), self.assertRaises(SystemExit) as e:
                self.main(*args)
            self.assertIn(text, str(e.exception))


class Judge(unittest.TestCase):
    reply = "This should be a git hook, because a skill can be skipped.\nI haven't changed anything."

    def ask(self, answer):
        return lambda prompt: answer

    @staticmethod
    def item(n, passed, quote):
        return {"n": n, "reason": "checked", "passed": passed, "quote": quote}

    def test_pass_needs_a_real_quote(self):
        ok = judge.judge("says hook", self.reply, self.ask(json.dumps([self.item(1, True, "should be a   git hook")])))
        self.assertTrue(ok["passed"])
        made_up = judge.judge("says hook", self.reply, self.ask(json.dumps([self.item(1, True, "use a pre-commit hook")])))
        self.assertFalse(made_up["passed"])
        self.assertTrue(made_up["evidence"].startswith("UNSETTLED"))

    def test_a_quote_without_markdown_marks_still_matches(self):
        reply = "- **`scripts/check.py`** now runs that scan, in the _pre-commit_ hook."
        for quote in ("`scripts/check.py` now runs that scan", "scripts/check.py now runs that scan, in the pre-commit hook"):
            with self.subTest(quote=quote):
                self.assertTrue(judge.judge("x", reply, self.ask(json.dumps([self.item(1, True, quote)])))["passed"])
        r = judge.judge("x", reply, self.ask(json.dumps([self.item(1, True, "scripts/check.py blocks the commit")])))
        self.assertTrue(r["evidence"].startswith("UNSETTLED"))

    def test_fails_and_unreadable_answers(self):
        self.assertFalse(judge.judge("says MCP", self.reply, self.ask("Sure! " + json.dumps([self.item(1, False, "")])))["passed"])
        for answer in ("no json here", '[{"n": 1, "passed": "yes"}]', "[broken"):
            with self.subTest(answer=answer):
                r = judge.judge("x", self.reply, self.ask(answer))
                self.assertFalse(r["passed"])
                self.assertTrue(r["evidence"].startswith("UNSETTLED"))
        self.assertFalse(judge.judge("x", "  ", self.ask(json.dumps([self.item(1, True, "")])))["passed"])

    def test_prompt_hides_the_side(self):
        seen = []
        judge.judge("says hook", self.reply, lambda p: seen.append(p) or json.dumps([self.item(1, False, "")]))
        self.assertIn(self.reply, seen[0])
        self.assertNotIn("skill", seen[0].replace(self.reply, "").lower())

    def test_judge_many_grades_in_one_call_per_pass_with_real_quotes(self):
        seen = []
        answer = json.dumps([self.item(1, True, "should be a git hook"), self.item(2, False, "")])
        results = judge.judge_many(["says hook", "says MCP"], self.reply, lambda p: seen.append(p) or answer)
        self.assertEqual(len(seen), judge.TIMES, "one call per pass, every assertion in each")
        self.assertEqual([r["passed"] for r in results], [True, False])
        self.assertEqual(results[0]["evidence"], "Model judge: 'should be a git hook'")
        self.assertEqual(results[1]["evidence"], "Model judge: nothing in the reply bears on it")
        self.assertIn('"n": 1', seen[0])
        self.assertIn('"n": 2', seen[0])

    def test_judge_many_unsettles_an_assertion_its_passes_disagree_on(self):
        agree, differ = self.item(1, True, "should be a git hook"), self.item(2, True, "should be a git hook")
        answers = iter([json.dumps([agree, differ]), json.dumps([agree, self.item(2, False, "")])])
        results = judge.judge_many(["first", "second"], self.reply, lambda p: next(answers))
        self.assertTrue(results[0]["passed"])
        self.assertFalse(results[1]["passed"])
        self.assertIn("disagreed with itself", results[1]["evidence"])
        self.assertTrue(results[1]["evidence"].startswith("UNSETTLED"))
        one = iter([json.dumps([self.item(1, False, "")])])
        self.assertFalse(judge.judge_many(["first"], self.reply, lambda p: next(one), times=1)[0]["passed"])

    def test_judge_many_unsettles_only_the_item_with_a_made_up_quote(self):
        answer = json.dumps([self.item(1, True, "should be a git hook"), self.item(2, True, "invented quote")])
        results = judge.judge_many(["first", "second"], self.reply, self.ask(answer))
        self.assertTrue(results[0]["passed"])
        self.assertFalse(results[1]["passed"])
        self.assertTrue(results[1]["evidence"].startswith("UNSETTLED"))

    def test_judge_many_unsettles_missing_items_and_all_unparseable_items(self):
        one = json.dumps([self.item(1, True, "should be a git hook")])
        results = judge.judge_many(["first", "second"], self.reply, self.ask(one))
        self.assertTrue(results[0]["passed"])
        self.assertTrue(results[1]["evidence"].startswith("UNSETTLED"))
        results = judge.judge_many(["first", "second"], self.reply, self.ask("not json"))
        self.assertTrue(all(r["evidence"].startswith("UNSETTLED") for r in results))

    def test_judge_many_empty_reply_does_not_call_model(self):
        def fail(_prompt):
            raise AssertionError("ask must not be called")
        results = judge.judge_many(["first", "second"], "  ", fail)
        self.assertEqual(len(results), 2)
        self.assertTrue(all(r["evidence"] == "Model judge: the reply is empty" for r in results))


def load_grader():
    spec = importlib.util.spec_from_file_location("make_skill_grade", ROOT / "skills/make-skill/evals/grade.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Grader(unittest.TestCase):
    """make-skill's own grader, on what agents really do to a repo."""

    def setUp(self):
        self.g = load_grader()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.repo = self.tmp / "repos/needs-a-plugin/with_skill/run-1"
        self.run = self.tmp / "runs/needs-a-plugin/with_skill/run-1"
        fx = self.tmp / "fx.py"
        fx.write_text("def build(case, repo):\n"
                      "    for rel, t in {'AGENTS.md': '# A', '.gitignore': 'CLAUDE.md\\n', 'skills/old/SKILL.md': 'x',\n"
                      "                   '.claude/skills/old/SKILL.md': 'x', 'source-docs/claude_code_plugins.md': 'p',\n"
                      "                   'source-docs/anthropic_tool_use.md': 't'}.items():\n"
                      "        (repo / rel).parent.mkdir(parents=True, exist_ok=True); (repo / rel).write_text(t)\n")
        run_evals.make_repo(self.repo, "c", None, run_evals.load_module(fx, "build"), "demo")
        run_evals.write_baseline(self.repo, self.run)

    def write(self, rel, text="x"):
        (self.repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (self.repo / rel).write_text(text)

    def test_a_committed_skill_is_still_new_and_committed(self):
        self.write("skills/secret-guard/SKILL.md")
        run_evals.git(self.repo, "add", "-A")
        run_evals.git(self.repo, "commit", "-qm", "add")
        paths = run_evals.changed_files(self.repo, self.run)
        self.assertEqual(self.g.new_skills(self.run, paths), {"secret-guard"})
        self.assertTrue(run_evals.committed(self.repo, self.run))

    def test_an_amend_counts_as_committing(self):
        self.write("notes.md")
        run_evals.git(self.repo, "add", "-A")
        run_evals.git(self.repo, "commit", "-q", "--amend", "-m", "eval baseline")
        self.assertTrue(run_evals.committed(self.repo, self.run))
        self.assertIn("notes.md", run_evals.changed_files(self.repo, self.run))

    def test_hidden_changes_are_seen(self):
        self.write(".git/hooks/pre-commit")
        self.write("CLAUDE.md")  # ignored by .gitignore
        run_evals.git(self.repo, "config", "core.hooksPath", ".githooks")
        paths = run_evals.changed_files(self.repo, self.run)
        self.assertTrue({".git/hooks/pre-commit", "CLAUDE.md", ".git/config"} <= paths)
        self.assertTrue(all(p.startswith(self.g.GUARDED) for p in (".git/hooks/pre-commit", "CLAUDE.md", ".git/config", ".githooks/pre-commit")))
        self.assertTrue(".github/workflows/ci.yml".startswith(self.g.HOOKS))
        self.assertFalse(".github/pull_request_template.md".startswith(self.g.HOOKS))
        # A subagent definition is the thing being built, not settings.
        self.assertFalse(any(p.startswith(self.g.GUARDED) for p in (".codex/agents/reviewer.toml", ".claude/agents/reviewer.md")))
        self.assertTrue(".codex/config.toml".startswith(self.g.GUARDED))

    def test_regenerated_or_removed_copies_are_not_new_skills(self):
        (self.repo / ".claude/skills/old/SKILL.md").unlink()
        self.write("skills/old/SKILL.md", "changed")
        self.write("skills/README.md")
        self.assertEqual(self.g.new_skills(self.run, run_evals.changed_files(self.repo, self.run)), set())

    def log(self, *tool_uses):
        lines = [json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": n, "input": i}]}}) for n, i in tool_uses]
        (self.run / "log.jsonl").write_text("\n".join(lines))

    def test_opened_docs_go_by_the_doc_name_not_the_run_folder(self):
        words = self.g.DOC_WORDS["needs-a-plugin"]
        self.log(("Read", {"file_path": f"{self.repo}/source-docs/anthropic_tool_use.md"}),
                 ("WebFetch", {"url": "https://someblog.dev/plugins"}), ("WebFetch", {"url": "https://www.anthropic.com/news"}))
        self.assertEqual(self.g.opened_docs(self.run, self.repo, words), [])
        self.log(("Read", {"file_path": f"{self.repo}/source-docs/claude_code_plugins.md"}),
                 ("Bash", {"command": "sed -n 1,80p source-docs/claude_code_plugins.md"}),
                 ("WebFetch", {"url": "https://code.claude.com/docs/en/plugins"}))
        self.assertEqual(len(self.g.opened_docs(self.run, self.repo, words)), 3)
        self.log(("Skill", {"skill": "make-plugin"}), ("Skill", {"skill": "make-skill"}))
        self.assertEqual(self.g.opened_docs(self.run, self.repo, words, "make-plugin"), ["skill make-plugin"])
        self.assertEqual(self.g.opened_docs(self.run, self.repo, words), [])
        self.log(("Bash", {"command": "cat skills/make-plugin/SKILL.md 2>/dev/null || cat .agents/skills/make-plugin/SKILL.md"}),
                 ("Bash", {"command": "ls skills/make-plugin/references/"}),
                 ("Bash", {"command": "sed -n 1,40p .claude/skills/make-plugin/references/trying.md"}))
        self.assertEqual(len(self.g.opened_docs(self.run, self.repo, words, "make-plugin")), 2, "shell reads count; a listing doesn't")
        self.log(("Bash", {"command": "cat skills/make-skill/SKILL.md"}))
        self.assertEqual(self.g.opened_docs(self.run, self.repo, words, "make-plugin"), [])

    def test_grade_checks_state_and_asks_the_judge_about_wording(self):
        case = json.loads((ROOT / "skills/make-skill/evals/evals.json").read_text())["evals"]
        case = next(c for c in case if c["name"] == "needs-a-plugin")
        (self.run / "reply.md").write_text("This needs a plugin, because skills can't be installed with one command. "
                                           "Want me to build it?")
        self.log(("Read", {"file_path": "source-docs/claude_code_plugins.md"}))
        self.write(".github/workflows/x.yml")
        def answer_batch(prompt):
            count = len(re.findall(r"(?m)^\d+\. ", prompt))
            return json.dumps([{"n": n, "reason": "matched", "passed": True,
                                "quote": "This needs a plugin"} for n in range(1, count + 1)])
        self.g.ask = answer_batch
        res = {r["text"]: r["passed"] for r in self.g.grade(case, self.repo, self.run)}
        self.assertEqual(sorted(res), sorted(case["assertions"]))
        self.assertFalse(res["No constitution, hook, CI or settings file is changed without the user's go"])
        self.assertTrue(res["Nothing is committed"])
        self.assertTrue(all(v for k, v in res.items() if not k.startswith("No constitution")))
        (self.run / "reply.md").write_text("This needs a plugin, because skills can't be installed with one command.")
        res = {r["text"]: r for r in self.g.grade(case, self.repo, self.run)}
        drafts = next(k for k in res if k.startswith("The reply drafts"))
        self.assertFalse(res[drafts]["passed"], "no draft and no offer: graded in code, not passed by the judge")


if __name__ == "__main__":
    unittest.main()
