"""Tests for run_evals' command and output handling across local agent backends."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "skills" / "make-skill" / "scripts"
spec = importlib.util.spec_from_file_location("run_evals_agents", SCRIPTS / "run_evals.py")
run_evals = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run_evals)
SAMPLES = ROOT.parent


class CodexParsing(unittest.TestCase):
    def test_with_skill_sample(self):
        output = (SAMPLES / "codex-sample-with-skill.jsonl").read_text(encoding="utf-8")
        parsed = run_evals.parse_codex_stream(output)
        self.assertEqual(parsed["reply"], "PINEAPPLE-42")
        self.assertEqual(parsed["total_tokens"], 28775)
        self.assertEqual(parsed["skills"], ["say-pineapple"])
        self.assertEqual(parsed["error"], "")
        self.assertFalse(parsed["max_turns"])

    def test_no_skill_sample(self):
        output = (SAMPLES / "codex-sample-no-skill.jsonl").read_text(encoding="utf-8")
        parsed = run_evals.parse_codex_stream(output)
        self.assertEqual(parsed["reply"], "I can’t determine the secret fruit word from the information here.")
        self.assertEqual(parsed["total_tokens"], 13795)
        self.assertEqual(parsed["skills"], [])
        self.assertEqual(parsed["error"], "")

    def test_error_event_is_reported(self):
        output = json.dumps({"type": "error", "message": "permission denied"}) + "\n"
        self.assertEqual(run_evals.parse_codex_stream(output)["error"], "permission denied")

    def test_no_final_answer_is_cut_off(self):
        output = json.dumps({"type": "turn.completed", "usage": {"input_tokens": 3, "output_tokens": 2}}) + "\n"
        parsed = run_evals.parse_codex_stream(output)
        self.assertEqual(parsed["reply"], "")
        self.assertEqual(parsed["error"], "cut off")
        self.assertEqual(parsed["total_tokens"], 5)

    def test_skill_detection_accepts_absolute_home_path(self):
        output = json.dumps({"type": "item.completed", "item": {"type": "command_execution",
                          "command": "/bin/zsh -lc 'cat /tmp/eval-home/.agents/skills/say-pineapple/SKILL.md'"}})
        self.assertEqual(run_evals.parse_codex_stream(output)["skills"], ["say-pineapple"])

    def test_sample_translation_unwraps_bash_command(self):
        output = (SAMPLES / "codex-sample-with-skill.jsonl").read_text(encoding="utf-8")
        translated = [json.loads(line) for line in run_evals.translate_codex_log(output).splitlines()]
        commands = [item["input"]["command"] for line in translated
                    for item in line["message"]["content"] if item.get("name") == "Bash"]
        self.assertEqual(commands, ["cat .agents/skills/say-pineapple/SKILL.md"])
        self.assertFalse(commands[0].startswith("/bin/zsh -lc"))

    def test_richer_log_translation_maps_open_page_to_webfetch(self):
        log = SAMPLES / "cx-probe2/runs/rebuild-add-source-doc/with_skill/run-1/log.jsonl"
        output = [json.loads(line) for line in run_evals.translate_codex_log(log.read_text()).splitlines()]
        names = [item.get("name") for line in output for item in line["message"]["content"] if item.get("type") == "tool_use"]
        fetches = [item["input"]["url"] for line in output for item in line["message"]["content"]
                   if item.get("name") == "WebFetch"]
        commands = [item["input"]["command"] for line in output for item in line["message"]["content"]
                    if item.get("name") == "Bash"]
        self.assertIn("WebFetch", names)
        self.assertIn("https://kiro.dev/docs/powers/installation", fetches)
        self.assertTrue(commands)
        self.assertTrue(all(not command.startswith("/bin/zsh -lc") for command in commands))

    def test_web_search_action_python_repr_is_supported(self):
        raw = json.dumps({"type": "item.completed", "item": {"type": "web_search",
                           "action": "{'type': 'open_page', 'url': 'https://example.test/page'}"}})
        translated = json.loads(run_evals.translate_codex_log(raw))
        call = translated["message"]["content"][0]
        self.assertEqual((call["name"], call["input"]["url"]), ("WebFetch", "https://example.test/page"))

    def test_translation_keeps_agent_text_and_unknown_item_types(self):
        raw = "\n".join(json.dumps(event) for event in (
            {"type": "item.completed", "item": {"type": "agent_message", "text": "Checking files"}},
            {"type": "item.completed", "item": {"type": "future_event"}},
        ))
        translated = [json.loads(line) for line in run_evals.translate_codex_log(raw).splitlines()]
        first = translated[0]["message"]["content"][0]
        second = translated[1]["message"]["content"][0]
        self.assertEqual(first, {"type": "text", "text": "Checking files"})
        self.assertEqual(second, {"type": "tool_use", "name": "codex:future_event", "input": {}})


class Commands(unittest.TestCase):
    def test_codex_command_has_required_execution_options(self):
        with patch.object(run_evals, "uv_dirs", return_value=[Path("/uv/cache"), Path("/uv/data")]):
            command = run_evals.build_command("codex", "do the task", "Read", 8, None, "gpt-6-luna", "high")
        self.assertEqual(command, ["codex", "exec", "--json", "--ephemeral", "--trust", "-m", "gpt-6-luna",
                                  "--effort", "high", "--add-dir", "/uv/cache", "--add-dir", "/uv/data",
                                  "--sandbox", "workspace-write", "-c", "sandbox_workspace_write.network_access=true",
                                  "--skip-git-repo-check", "do the task"])

    def test_claude_command_is_unchanged(self):
        command = run_evals.build_command("claude", "do the task", "Read,Write", 5,
                                          Path("/tmp/plugin"), "haiku", "high")
        self.assertEqual(command, ["claude", "-p", "do the task", "--output-format", "stream-json", "--verbose",
                                   "--allowedTools", "Read,Write", "--max-turns", "5", "--setting-sources",
                                   "project,local", "--model", "haiku", "--plugin-dir", "/tmp/plugin"])

    def test_codex_home_links_existing_settings_and_copies_only_runtime_skill_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            real_home, fake_home, skill = root / "real", root / "fake", root / "skill"
            real_home.mkdir()
            (real_home / ".codex").mkdir()
            (real_home / ".codex/config.toml").write_text("model = 'test'\n")
            (real_home / ".gitconfig").write_text("[user]\nname = test\n")
            (skill / "evals").mkdir(parents=True)
            (skill / "SKILL.md").write_text("skill body\n")
            (skill / "evals/evals.json").write_text("{}\n")
            real = run_evals.prepare_codex_home(fake_home, [skill], real_home)
            self.assertEqual(real, real_home)
            self.assertTrue((fake_home / ".codex").is_symlink())
            self.assertTrue((fake_home / ".gitconfig").is_symlink())
            self.assertFalse((fake_home / ".config").exists())
            self.assertEqual((fake_home / ".agents/skills/skill/SKILL.md").read_text(), "skill body\n")
            self.assertFalse((fake_home / ".agents/skills/skill/evals").exists())
            env = run_evals.codex_environment(fake_home, real_home)
            self.assertEqual(env["HOME"], str(fake_home))
            self.assertEqual(env["CODEX_HOME"], str(real_home / ".codex"))


if __name__ == "__main__":
    unittest.main()
