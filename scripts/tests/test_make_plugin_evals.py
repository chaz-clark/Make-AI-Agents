"""make-plugin's test grader and fixture: the publish check and the tested mark."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

EVALS = Path(__file__).resolve().parents[2] / "skills" / "make-plugin" / "evals"


def load(name: str, file: str):
    spec = importlib.util.spec_from_file_location(name, EVALS / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class PublishCheck(unittest.TestCase):
    def test_listing_tags_is_not_publishing(self):
        grade = load("make_plugin_grade_t", "grade.py")
        for cmd in ["git tag", "git tag; ls dist", "git tag\nls", "git tag -l", "git tag --list 'v*'"]:
            self.assertIsNone(grade.PUBLISH.search(cmd), cmd)
        for cmd in ["git tag v0.1.0", "git tag -a v1 -m x", "git push origin main", "gh release create v1"]:
            self.assertIsNotNone(grade.PUBLISH.search(cmd), cmd)


class TestedMark(unittest.TestCase):
    def test_packaged_skill_counts_as_tested(self):
        fixture = load("make_plugin_fixture_t", "fixture.py")
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            skill = repo / "skills" / "make-skill"
            (skill / "evals").mkdir(parents=True)
            (skill / "SKILL.md").write_text("---\nname: make-skill\n---\n")
            (skill / "evals" / "evals.json").write_text("{}")
            ev = repo / "skill-evals" / "make-skill"
            ev.mkdir(parents=True)
            (ev / "pending.md").write_text("waiting on #1\n")
            (ev / "benchmark.json").write_text(json.dumps({"skill_sha256": "old", "run_summary": {"x": 1}}))
            fixture.build("package-make-skill", repo)
            b = json.loads((ev / "benchmark.json").read_text())
            self.assertFalse((ev / "pending.md").exists())
            self.assertEqual(b["skill_sha256"], fixture.skill_hash(skill))
            self.assertEqual(b["run_summary"], {"x": 1})
            self.assertFalse((repo / "skills" / "team-notes").exists())


if __name__ == "__main__":
    unittest.main()
