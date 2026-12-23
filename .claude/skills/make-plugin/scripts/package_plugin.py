#!/usr/bin/env python3
"""Package finished skills as a plugin folder, or check one. Standard library only.

Writes the open Agent Plugins manifest (plugin.json) and Claude Code's
(.claude-plugin/plugin.json). Builds in a temporary folder, checks it, and only then
moves it to --out. If any check fails, nothing is written. It never publishes.

Usage:
  python3 package_plugin.py build --name my-plugin --version 0.1.0 \\
      --description "What it does and for whom" --license MIT --license-file LICENSE \\
      --author "Name to show publicly" --out dist/my-plugin skills/one skills/two
  python3 package_plugin.py check dist/my-plugin
Add --private WORD (repeatable) for names or terms that must not appear, and
--allow FILE:LINE (repeatable) for a finding the user has looked at and called a false alarm.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

# Codex 0.179.0 rejects a 1.1.0 manifest (tested 2026-12-21). Skills need nothing newer than 1.0.0.
SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
MANIFESTS = ("plugin.json", ".claude-plugin/plugin.json")
LEFTOVERS = {"__pycache__", ".DS_Store", ".git", ".venv", "node_modules", ".pytest_cache"}
NAME = re.compile(r"(?!.*--)[a-z0-9]([a-z0-9-]{0,62}[a-z0-9])?")
SEMVER = re.compile(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
                    r"(-(0|[1-9]\d*|\d*[a-z-][0-9a-z-]*)(\.(0|[1-9]\d*|\d*[a-z-][0-9a-z-]*))*)?"
                    r"(\+[0-9a-z-]+(\.[0-9a-z-]+)*)?", re.I | re.A)
FIELDS = {"$schema", "name", "displayName", "version", "description", "author", "homepage", "repository",
          "license", "privacyPolicyUrl", "termsOfServiceUrl", "keywords", "extensions"}
# Licence id prefix -> words its text must contain.
LICENCE_TEXT = {"mit": "permission is hereby granted, free of charge", "apache": "apache license",
                "bsd": "redistribution and use in source and binary forms", "gpl": "gnu general public license",
                "lgpl": "gnu lesser general public license", "agpl": "gnu affero general public license",
                "mpl": "mozilla public license", "isc": "permission to use, copy, modify", "cc": "creative commons",
                "unlicense": "free and unencumbered"}
NOT_A_LICENCE = re.compile(r"(?i)\W*((unlicensed|none|todo|tbd|unknown|noassertion|n/a)\W*|proprietary\b.*)?")
NAMED = r"[\w-]*(?:secret|token|passw(?:or)?d|passwd|_pass|api[_-]?key|access[_-]?key|private[_-]?key|auth[_-]?key)[\w-]*"
SECRETS = {
    "Anthropic or OpenAI key": r"\b(sk-(?=[\w-]*\d)[\w-]{20,}|sk-ant-[\w-]{20,})",
    "Google key": r"\b(AIza[\w-]{35})",
    "GitHub token": r"\b(gh[pousr]_[A-Za-z0-9]{36,}|github_pat_\w{50,})",
    "GitLab token": r"\b(glpat-[\w-]{20,})",
    "Hugging Face or npm token": r"\b((?:hf|npm)_[A-Za-z0-9]{30,})",
    "Stripe key": r"\b([sr]k_(?:live|test)_[A-Za-z0-9]{16,})",
    "AWS key": r"\b((?:AKIA|ASIA)[A-Z0-9]{16})\b",
    "Slack token": r"\b(xox[abeprs]-[A-Za-z0-9-]{20,})",
    "Slack webhook": r"(hooks\.slack\.com/services/\w+/\w+/\w+)",
    "JSON web token": r"\b(eyJ[\w-]{10,}\.eyJ[\w-]{10,}\.[\w-]{10,})",
    "private key": r"(-----BEGIN [A-Z ]*PRIVATE KEY-----)",
    "password in a URL": r"://[^\s/:@]+:([^\s/@]{6,})@",
    "authorization value": r"(?i)\b(?:bearer|basic)\s+(?=[\w.~+/=-]*\d)([\w.~+/=-]{16,})",
    "value given to a secret-looking name":
        rf"(?i){NAMED}[\"']?\s*(?:[:=,]|=>|\s)\s*[\"']((?=[^\"']*(?:\d|[^\w\s\"'-]|(?-i:[a-z][A-Z])))[^\"'\s]{{8,}})[\"']",
    "value assigned to a secret-looking name":
        rf"(?i){NAMED}\s*(?:[:=]\s*|\s+)(?=[\w/+.=-]*\d)(?=[\w/+.=-]*[a-z])([\w/+=-]{{16,}})(?![\w(.\[])",
}
PLACEHOLDER = re.compile(r"(?i)your[_-]|example|placeholder|change-?me|goes[_-]here|\.\.\.|[<>{}$]")
EMAIL = re.compile(r"[\w.%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
PUBLIC_EMAIL = re.compile(r"(?i)^(noreply|no-reply|git|you|your[._-]?name|user|name)@|@(?:[a-z0-9-]+\.)*example\.(?:com|org|net)$"
                          r"|@your|@users\.noreply\.github\.com$|\.(png|jpe?g|gif|svg|webp)$")
HOME_PATH = re.compile(r"(?<![\w.])(?:/Users/|/home/|/Volumes/|[A-Z]:[\\/]+Users[\\/]+)(?!(?:you|user|name|username|runner|shared)\b)[A-Za-z0-9][\w.-]*", re.I)
PRIVATE_FILE = re.compile(r"(?i)^\.env(\..+|rc)?$|\.env$|\.local\.(md|json)$|\.(pem|key|p12|pfx|jks|keystore|ppk)$|^id_(rsa|dsa|ecdsa|ed25519)$"
                          r"|^\.?(git-)?credentials(\.|$)|^\.(netrc|npmrc|pypirc|aws|ssh|gnupg)$|^secrets?\.\w+$|^tokens?\.json$")
IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico"}


def frontmatter(text: str) -> dict[str, str]:
    """Top-level keys as plain strings, folded and literal blocks included. Enough for name, description and license."""
    m = re.match(r"---\r?\n(.*?)\r?\n---\r?(\n|$)", text, re.S)
    out: dict[str, str] = {}
    key = ""
    for line in (m[1] if m else "").splitlines():
        if top := re.match(r"([A-Za-z_-]+):(?:\s+(.*))?$", line):
            key, value = top[1], (top[2] or "").strip()
            out[key] = "" if re.fullmatch(r"[>|][+-]?\d?|#.*", value) else value
        elif key and line[:1].isspace():
            out[key] = f"{out[key]} {line.strip()}".strip()
    return {k: v.strip().strip("\"'").strip() for k, v in out.items()}


def is_licence(name: object, text: str) -> bool:
    """A real licence id whose text matches, or any other id with a text that reads like a licence."""
    if not isinstance(name, str) or NOT_A_LICENCE.fullmatch(name.strip()):
        return False
    text = " ".join(text.lower().split())
    want = LICENCE_TEXT.get(re.split(r"[^a-z]", name.strip().lower())[0])
    return want in text if want else len(text) > 100 and bool(re.search(r"licen[cs]e|copyright", text))


def is_secret(value: str) -> bool:
    if value.startswith("-----"):
        return True
    body = re.sub(r"^[A-Za-z]{2,6}[-_]", "", value)
    return not PLACEHOLDER.search(value) and max(map(body.count, set(body)), default=0) < 0.6 * len(body)


def scan(rel: str, text: str, private: list[str]) -> list[tuple[str, str]]:
    """(FILE:LINE, problem) for secrets, addresses, home paths and private terms. Never repeats the value."""
    found = set()
    for n, line in enumerate(text.splitlines(), 1):
        for kind, pattern in SECRETS.items():
            if any(is_secret(m[1]) for m in re.finditer(pattern, line)):
                found.add((n, f"possible {kind}"))
        if any(not PUBLIC_EMAIL.search(e) for e in EMAIL.findall(line)):
            found.add((n, "email address"))
        if HOME_PATH.search(line):
            found.add((n, "path from someone's computer"))
    for word in private:
        parts = [re.escape(w) for w in re.split(r"[\s_-]+", word) if w]
        for m in re.finditer(r"[\s_-]*".join(parts), text, re.I) if parts else ():
            found.add((text.count("\n", 0, m.start()) + 1, "a term you marked private"))
    return [(f"{rel}:{n}", what) for n, what in sorted(found)]


def check(root: Path, private: list[str], allow: list[str]) -> list[str]:
    if not root.is_dir():
        return [f"{root} is not a folder"]
    bad: list[str] = []
    text_of = lambda p: p.read_text(encoding="utf-8") if p.is_file() else ""
    licence = text_of(root / "LICENSE")
    manifests: dict[str, dict] = {}
    for rel in MANIFESTS:
        try:
            data = json.loads((root / rel).read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("not a JSON object")
            manifests[rel] = data
        except (OSError, ValueError) as e:
            bad.append(f"{rel}: missing or not valid JSON ({e.__class__.__name__})")
    for rel, m in manifests.items():
        if not NAME.fullmatch(str(m.get("name", ""))):
            bad.append(f"{rel}: name {m.get('name')!r} must be 1-64 lowercase letters, digits and single hyphens")
        if not SEMVER.fullmatch(str(m.get("version", ""))):
            bad.append(f"{rel}: version {m.get('version')!r} must look like 1.2.3")
        if not isinstance(m.get("description"), str) or not m["description"].strip():
            bad.append(f"{rel}: no description")
        author = m.get("author")
        if not isinstance(author, dict) or not isinstance(author.get("name"), str) or not author["name"].strip():
            bad.append(f"{rel}: author must be an object with a name")
        if not is_licence(m.get("license"), licence):
            bad.append(f"{rel}: license {m.get('license')!r} isn't a licence, or LICENSE is missing or holds a different text")
    if p := manifests.get("plugin.json"):
        if p.get("$schema") != SCHEMA:
            bad.append(f"plugin.json: $schema must be {SCHEMA}")
        bad += [f"plugin.json: unknown field {k!r}" for k in sorted(set(p) - FIELDS)]
    if len(manifests) == 2:
        a, b = manifests.values()
        bad += [f"the two manifests disagree on {k}" for k in ("name", "version", "description", "license") if a.get(k) != b.get(k)]
    if len(text_of(root / "README.md").split()) < 40:
        bad.append("README.md: missing or under 40 words")
    for rel in ("mcp.json", ".mcp.json", "hooks.json", "hooks/hooks.json"):
        if (root / rel).is_file():
            try:
                json.loads(text_of(root / rel))
            except ValueError:
                bad.append(f"{rel}: not valid JSON")

    folders = sorted(p for p in (root / "skills").iterdir() if p.is_dir()) if (root / "skills").is_dir() else []
    if not folders:
        bad.append("skills/: no skills")
    for d in folders:
        fm = frontmatter(text_of(d / "SKILL.md"))
        if fm.get("name") != d.name or not NAME.fullmatch(d.name):
            bad.append(f"skills/{d.name}: SKILL.md must exist and its name must be a valid match for the folder")
        if not fm.get("description"):
            bad.append(f"skills/{d.name}: no description")
        own = " ".join(text_of(p) for p in d.glob("LICENSE*"))
        stated = fm.get("license", "")
        licence_text = own or licence
        known = re.split(r"[^a-z]", stated.lower())[0] in LICENCE_TEXT if stated else False
        if stated and (not is_licence(stated, licence_text) or not (known or own)):
            bad.append(f"skills/{d.name}: declared licence {stated!r} does not match a usable licence file")
        elif not stated and not is_licence("own", own):
            bad.append(f"skills/{d.name}: no usable licence; set `license` in its frontmatter or include its LICENSE file")

    def unreadable(e: OSError) -> None:
        raise e

    for folder, dirs, files in os.walk(root, onerror=unreadable):
        for name in sorted(dirs + files):
            p = Path(folder) / name
            rel = p.relative_to(root).as_posix()
            if p.is_symlink():
                bad.append(f"{rel}: symlink; plugins must contain real files")
            elif name in LEFTOVERS or p.suffix == ".pyc":
                bad.append(f"{rel}: leftover file, remove it")
            elif PRIVATE_FILE.search(name):
                bad.append(f"{rel}: looks like a private file")
            else:
                bad += [f"{rel}: file name has {what}" for _, what in scan(rel, name, private)]
                if p.is_file() and p.suffix.lower() not in IMAGES:
                    try:
                        text = p.read_bytes().decode("utf-8")
                        if "\0" in text:
                            raise ValueError
                    except ValueError:
                        bad.append(f"{rel}: not a text file, so it can't be checked")
                        continue
                    bad += [f"{where}: {what}" for where, what in scan(rel, text, private) if where not in allow]
        dirs[:] = [d for d in dirs if d not in LEFTOVERS and not (Path(folder) / d).is_symlink()]
    return bad


def readme(a: argparse.Namespace, skills: dict[str, str]) -> str:
    rows = "\n".join(f"- **{n}:** {d}" for n, d in skills.items())
    return (f"# {a.name}\n\n{a.description}\n\n## Skills\n\n{rows}\n\n## Use\n\nInstall the plugin, start a new session, and ask for "
            f"the work in your own words. The agent loads a skill when your request matches its description. In Claude Code you can "
            f"also type `/{a.name}:<skill>`.\n\n## Licence\n\n{a.license}. See `LICENSE`. A skill with its own `LICENSE` file keeps that licence.\n")


def build(a: argparse.Namespace) -> list[str]:
    if a.out.exists() or a.out.is_symlink():
        return [f"{a.out} already exists; choose a new folder or remove it yourself"]
    names = [s.resolve().name for s in a.skills]
    problems = [f"{s}: no SKILL.md" for s in a.skills if not (s / "SKILL.md").is_file()]
    problems += [f"--out is inside the skill {s}" for s in a.skills if s.resolve() in a.out.resolve().parents]
    problems += [f"two skills are both named {n}" for n in sorted({n for n in names if names.count(n) > 1})]
    if not a.license_file.is_file():
        problems.append(f"licence file {a.license_file} not found")
    if a.readme and not a.readme.is_file():
        problems.append(f"README file {a.readme} not found")
    if problems:
        return problems
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "plugin"
        (root / ".claude-plugin").mkdir(parents=True)
        described = {}
        for src, name in zip(a.skills, names):
            top = src.resolve()

            def skip(folder: str, items: list[str], top: Path = top) -> set[str]:
                out = {i for i in items if i in LEFTOVERS or i.endswith(".pyc")}
                # A skill's own tests are for its maintainers, not the people installing it.
                return out | ({"evals"} & set(items) if Path(folder) == top else set())

            shutil.copytree(top, root / "skills" / name, symlinks=True, ignore=skip)
            described[name] = frontmatter((top / "SKILL.md").read_text(encoding="utf-8")).get("description", "")
        meta = {"name": a.name, "version": a.version, "description": a.description,
                "author": {"name": a.author}, "license": a.license}
        for rel, data in zip(MANIFESTS, ({"$schema": SCHEMA, **meta}, meta)):
            (root / rel).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        shutil.copyfile(a.license_file, root / "LICENSE")
        (root / "README.md").write_text(a.readme.read_text(encoding="utf-8") if a.readme else readme(a, described), encoding="utf-8")
        if problems := check(root, a.private, a.allow):
            return problems
        a.out.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(root), str(a.out))
    return []


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    b = sub.add_parser("build", help="package skills into a new plugin folder")
    b.add_argument("skills", nargs="+", type=Path, help="finished skill folders")
    for flag in ("--name", "--version", "--description", "--license", "--author"):
        b.add_argument(flag, required=True)
    b.add_argument("--license-file", type=Path, required=True)
    b.add_argument("--readme", type=Path, help="your own README; otherwise one is generated")
    b.add_argument("--out", type=Path, required=True)
    c = sub.add_parser("check", help="check an existing plugin folder")
    c.add_argument("plugin", type=Path)
    for p in (b, c):
        p.add_argument("--private", action="append", default=[], metavar="WORD")
        p.add_argument("--allow", action="append", default=[], metavar="FILE:LINE")
    a = ap.parse_args(argv)
    target = a.out if a.command == "build" else a.plugin
    try:
        problems = build(a) if a.command == "build" else check(a.plugin, a.private, a.allow)
    except (OSError, UnicodeError) as e:
        problems = [f"couldn't read or write a file: {e}"]
    if problems:
        print("\n".join(f"FAIL  {p}" for p in problems), file=sys.stderr)
        print("blocked: nothing written" if a.command == "build" else "blocked: do not share this plugin", file=sys.stderr)
        return 1
    for where in a.allow:
        print(f"allowed on the user's decision: {where}")
    print(f"ok: {target}" + (" written; not published" if a.command == "build" else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
