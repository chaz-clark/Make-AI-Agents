"""Embedded upstream skills: drift, missing licence, and the refresh (no network)."""
from __future__ import annotations

import io
import json
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import check  # noqa: E402
import generate_adapters  # noqa: E402
import refresh_upstream_skills as refresh  # noqa: E402

MIT = b"MIT License\n\nCopyright (c) 2026 Someone\n\nPermission is hereby granted, free of charge, to any person\n"
SKILL = b"---\nname: up-skill\ndescription: Use when testing.\ndisable-model-invocation: true\n---\n\nDo it.\n"


def upstream(**extra) -> dict[str, bytes]:
    return {"LICENSE": MIT, "skills/eng/up-skill/SKILL.md": SKILL, "skills/eng/up-skill/agents/openai.yaml": b"a: 1\n",
            "skills/eng/other/SKILL.md": b"not ours", **extra}


class Embedded(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.skill = self.root / "skills" / "up-skill"
        (self.root / "skills").mkdir()
        (self.root / check.UPSTREAM_RECORD).write_text(json.dumps({"repo": "a/b", "skills": {"up-skill": {}}}))
        (self.root / "AGENTS.md").write_text("## Skills\n\n| Skill | Use |\n|---|---|\n| `up-skill` | x |\n")
        self.changed = self.refresh()

    def refresh(self, **extra):
        changed = refresh.apply(self.root, upstream(**extra), "v1", "abc")
        generate_adapters.run(self.root, check=False)
        return changed

    def errors(self):
        generate_adapters.run(self.root, check=False)
        return check.run(self.root)[0]

    def test_refresh_embeds_only_the_named_skill_and_passes_without_evals(self):
        self.assertEqual(self.changed, ["up-skill"])
        self.assertEqual((self.skill / "SKILL.md").read_bytes(), SKILL)
        self.assertFalse((self.root / "skills" / "other").exists())
        self.assertEqual(self.errors(), [])

    def test_second_refresh_changes_nothing(self):
        before = (self.root / check.UPSTREAM_RECORD).read_bytes()
        self.assertEqual(self.refresh(), [])
        self.assertEqual((self.root / check.UPSTREAM_RECORD).read_bytes(), before)

    def test_refresh_takes_upstream_edits_and_drops_removed_files(self):
        files = upstream(**{"skills/eng/up-skill/SKILL.md": SKILL + b"More.\n"})
        del files["skills/eng/up-skill/agents/openai.yaml"]
        self.assertEqual(refresh.apply(self.root, files, "v2", "def"), ["up-skill"])
        self.assertFalse((self.skill / "agents").exists())
        self.assertEqual(self.errors(), [])

    def test_edited_added_or_deleted_file_fails(self):
        for change in (lambda: (self.skill / "SKILL.md").write_bytes(SKILL + b"x"),
                       lambda: (self.skill / "extra.md").write_text("x"),
                       lambda: (self.skill / "agents" / "openai.yaml").unlink()):
            self.refresh()
            change()
            self.assertTrue(any("differs from the recorded" in e for e in self.errors()))

    def test_missing_or_gutted_licence_fails(self):
        (self.skill / "LICENSE").write_text("MIT")
        self.assertTrue(any("notice is missing" in e for e in self.errors()))
        (self.skill / "LICENSE").unlink()
        self.assertTrue(any("notice is missing" in e for e in self.errors()))

    def test_record_without_version_or_folder_fails(self):
        f = self.root / check.UPSTREAM_RECORD
        rec = json.loads(f.read_text())
        f.write_text(json.dumps({**rec, "version": ""}))
        self.assertTrue(any("version and commit" in e for e in self.errors()))
        rec["skills"]["gone"] = {}
        f.write_text(json.dumps(rec))
        self.assertTrue(any("skills/gone does not exist" in e for e in self.errors()))

    def test_refresh_writes_nothing_if_a_skill_or_the_licence_is_gone(self):
        before = check.full_hash(self.skill)
        for files in ({"LICENSE": MIT}, upstream(LICENSE=b"All rights reserved")):
            with self.assertRaises(SystemExit):
                refresh.apply(self.root, files, "v2", "def")
        self.assertEqual(check.full_hash(self.skill), before)

    def test_tarball_drops_top_folder_and_unsafe_paths(self):
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz") as t:
            for name in ("top/skills/a.md", "top/../../evil"):
                info = tarfile.TarInfo(name)
                info.size = 1
                t.addfile(info, io.BytesIO(b"x"))
        self.assertEqual(refresh.read_tarball(buf.getvalue()), {"skills/a.md": b"x"})


if __name__ == "__main__":
    unittest.main()
