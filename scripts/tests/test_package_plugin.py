"""make-plugin's packager: each check blocks, nothing is written on failure."""
import importlib.util
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("package_plugin", ROOT / "skills/make-plugin/scripts/package_plugin.py")
pp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pp)


MIT = (ROOT / "LICENSE").read_text()
MIXED = "a7Kd92LmQx4Rt8Vb" + "3Zc6Nw1Ys5Pf0HjGe2Uq"


class Package(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.skill = self.root / "skills" / "demo"
        (self.skill / "evals").mkdir(parents=True)
        (self.skill / "scripts" / "__pycache__").mkdir(parents=True)
        (self.skill / "scripts" / "__pycache__" / "a.pyc").write_bytes(b"x")
        (self.skill / "evals" / "evals.json").write_text("{}")
        self.md("Do the thing with care.")
        (self.root / "LICENSE").write_text(MIT)
        self.out = self.root / "dist" / "demo-plugin"

    def md(self, body, head="name: demo\ndescription: Does the thing. Use when asked.\nlicense: MIT"):
        (self.skill / "SKILL.md").write_text(f"---\n{head}\n---\n\n{body}\n")

    def run_it(self, *args):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = pp.main(list(args))
        return code, err.getvalue()

    def build(self, **over):
        o = {"name": "demo-plugin", "version": "0.1.0", "description": "Does the thing for people who need it",
             "license": "MIT", "license-file": self.root / "LICENSE", "author": "Demo", "out": self.out, **over}
        return self.run_it("build", str(self.skill), *[x for k, v in o.items() for x in (f"--{k}", str(v))])

    def blocked(self, text, **over):
        code, err = self.build(**over)
        self.assertEqual(code, 1)
        self.assertIn(text, err)
        self.assertFalse(self.out.exists())

    def test_builds_both_manifests_without_leftovers_or_tests(self):
        self.assertEqual(self.build(), (0, ""))
        files = {p.relative_to(self.out).as_posix() for p in self.out.rglob("*") if p.is_file()}
        self.assertEqual(files, {"plugin.json", ".claude-plugin/plugin.json", "LICENSE", "README.md", "skills/demo/SKILL.md"})
        self.assertEqual(json.loads((self.out / "plugin.json").read_text())["$schema"], pp.SCHEMA)

    def test_blocks_secrets_without_printing_them(self):
        key = "sk-" + "ant-a1B2c3D4e5F6g7H8i9J0k1"
        self.md(f"Use {key}")
        self.blocked("SKILL.md:7: possible Anthropic or OpenAI key")
        self.assertNotIn(key, self.build()[1])

    def test_blocks_many_kinds_of_secret(self):
        for line in (f'SECRET_KEY = "{MIXED}"', f"aws_secret_access_key = {MIXED}", f"DB_PASS={MIXED}", 'password = "Tr0ub4dor&3"',
                     'password = "correctHorseBatteryStaple"', f'os.environ.get("TOKEN", "{MIXED}")', f"run --token {MIXED}",
                     f"Authorization: Bearer {MIXED}", "sk_" + "live_" + MIXED, "glpat-" + MIXED, "hf_" + MIXED,
                     "ghp_" + "x" * 10 + MIXED, "https://hooks." + f"slack.com/services/T0/B0/{MIXED}", f"postgres://app:{MIXED}@db/x"):
            with self.subTest(line):
                self.md(line)
                self.blocked("SKILL.md:7: possible")

    def test_ordinary_text_is_not_blocked(self):
        for line in ("logo@2x.png", "you@yourcompany.com", "/home/runner/work", "https://site.com/home/dashboard",
                     "see sk-learn-pipelines-and-models-guide", "sk-ant-YOUR_API_KEY_GOES_HERE", 'token = "<your token>"',
                     "token = get_token_from_environment2(x)", '"total_tokens": 84852', "password: str"):
            with self.subTest(line):
                self.md(line)
                self.assertEqual(self.build(), (0, ""))
                pp.shutil.rmtree(self.out)

    def test_allow_covers_one_line_only(self):
        self.md("pat@realcompany.com\nsam@realcompany.com")
        code, err = self.build(allow="skills/demo/SKILL.md:7")
        self.assertEqual(code, 1)
        self.assertEqual(err.count("email address"), 1)

    def test_blocks_private_and_unreadable_files(self):
        for name, data, text in ((".npmrc", b"x", "private file"), ("prod.env", b"x", "private file"), ("a.zip", b"PK\xff", "not a text file"),
                                 ("n.txt", "token".encode("utf-16"), "not a text file"), ("falcon.md", b"x", "file name has"),
                                 ("pat@corp.com.txt", b"x", "file name has")):
            with self.subTest(name):
                f = self.skill / name
                f.write_bytes(data)
                self.blocked(text, private="falcon")
                f.unlink()

    def test_private_terms_match_other_spellings(self):
        for body in ("ProjectFalcons", "project_falcon", "project\nfalcon"):
            with self.subTest(body):
                self.md(body)
                self.blocked("marked private", private="project falcon")

    def test_licence_must_be_real_and_match(self):
        self.blocked("different text", license="Apache-2.0")
        self.blocked("isn't a licence", license="UNLICENSED")
        self.md("x", head="name: demo\ndescription: Does it.\nlicense: Proprietary")
        self.blocked("skills/demo: declared licence 'Proprietary'")

    def test_skill_licence_must_match_its_licence_text(self):
        self.md("x", head="name: demo\ndescription: Does it.\nlicense: Apache-2.0")
        self.blocked("declared licence 'Apache-2.0' does not match")
        self.md("x", head="name: demo\ndescription: Does it.\nlicense: imaginary-license")
        self.blocked("declared licence 'imaginary-license' does not match")

    def test_folded_description(self):
        self.md("x", head="name: demo\ndescription: >\n  Does the\n  thing.\nlicense: MIT")
        self.assertEqual(self.build()[0], 0)
        self.assertIn("**demo:** Does the thing.", (self.out / "README.md").read_text())

    def test_bad_files_fail_cleanly(self):
        (self.skill / "SKILL.md").write_bytes(b"\xff\xfe")
        self.blocked("couldn't read or write")

    def test_allows_placeholders(self):
        self.md("Use sk-xxxxxxxxxxxxxxxxxxxxxxxx, me@example.com and /Users/<you>/project")
        self.assertEqual(self.build()[0], 0)

    def test_blocks_private_data(self):
        for body, text in (("Ask pat@realcompany.com", "email address"), ("See /Users/" + "pat/notes", "path from someone's computer"),
                           ("For Project Falcon only", "marked private")):
            with self.subTest(text):
                self.md(body)
                self.blocked(text, private="project falcon")

    def test_blocks_missing_licence(self):
        self.blocked("not found", **{"license-file": self.root / "nope"})
        (self.root / "LICENSE").write_text("MIT")
        self.blocked("holds a different text")
        (self.root / "LICENSE").write_text(MIT)
        self.md("x", head="name: demo\ndescription: Does it.")
        self.blocked("skills/demo: no usable licence")

    def test_blocks_bad_version_and_name(self):
        self.blocked("must look like 1.2.3", version="1.0")
        self.blocked("must look like 1.2.3", version="01.2.3")
        self.blocked("must be 1-64", name="Demo--Plugin")

    def test_blocks_symlinks_and_existing_output(self):
        (self.skill / "link").symlink_to(self.root / "LICENSE")
        self.blocked("symlink")
        (self.skill / "link").unlink()
        self.out.mkdir(parents=True)
        self.assertIn("already exists", self.build()[1])

    def test_check_catches_later_edits(self):
        self.build()
        p = self.out / "plugin.json"
        data = json.loads(p.read_text())
        p.write_text(json.dumps({**data, "$schema": "https://example.com/wrong.json", "version": "0.2.0"}))
        code, err = self.run_it("check", str(self.out))
        self.assertEqual(code, 1)
        self.assertIn("$schema must be", err)
        self.assertIn("disagree on version", err)


if __name__ == "__main__":
    unittest.main()
