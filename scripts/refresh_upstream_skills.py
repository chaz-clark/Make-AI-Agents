#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""Refresh the skills embedded from Matt Pocock's MIT-licensed repo.

Copies the skills named in skills/upstream.json from a release of the upstream repo,
byte for byte, puts the upstream licence in each skill's folder, records the version,
commit and content hashes in skills/upstream.json, and regenerates the tool copies.
Running it again on the same release changes nothing. Local edits to an embedded
skill are overwritten: send changes upstream, or write a skill of our own.

Usage:
  uv run scripts/refresh_upstream_skills.py               # latest release
  uv run scripts/refresh_upstream_skills.py --ref v1.3.2  # a given release
"""
from __future__ import annotations

import argparse
import io
import json
import shutil
import sys
import tarfile
import urllib.request
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402
import generate_adapters  # noqa: E402


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "skills-refresh"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def read_tarball(data: bytes) -> dict[str, bytes]:
    """{"path/in/repo": bytes} for every regular file, without the archive's top folder."""
    out = {}
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        for m in tar:
            parts = PurePosixPath(m.name).parts[1:]
            if m.isfile() and parts and ".." not in parts:
                out["/".join(parts)] = tar.extractfile(m).read()
    return out


def pick_skill(files: dict[str, bytes], name: str) -> tuple[str, dict[str, bytes]]:
    """(upstream folder, files relative to it) for one skill, wherever its category folder is."""
    folders = [p.removesuffix("/SKILL.md") for p in files
               if p.startswith("skills/") and p.endswith(f"/{name}/SKILL.md")]
    if len(folders) != 1:
        sys.exit(f"error: expected one upstream skill named {name}, found {folders or 'none'}")
    prefix = folders[0] + "/"
    return folders[0], {p.removeprefix(prefix): b for p, b in files.items() if p.startswith(prefix)}


def apply(root: Path, files: dict[str, bytes], version: str, commit: str) -> list[str]:
    """Write the embedded skills and the record; return the names of skills that changed."""
    record_path = root / check.UPSTREAM_RECORD
    record = json.loads(record_path.read_text(encoding="utf-8"))
    licence = files.get("LICENSE", b"")
    if not check.is_mit_notice(licence.decode("utf-8", "replace")):
        sys.exit("error: the upstream LICENSE is missing or is no longer MIT; nothing written")
    picked = {name: pick_skill(files, name) for name in sorted(record["skills"])}  # all found before any write
    changed = []
    for name, (folder, content) in picked.items():
        dest = root / "skills" / name
        before = check.full_hash(dest) if dest.is_dir() else None
        if dest.is_dir():
            shutil.rmtree(dest)
        for rel, data in {**content, "LICENSE": licence}.items():
            f = dest / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(data)
        after = check.full_hash(dest)
        if after != before:
            changed.append(name)
        record["skills"][name] = {**record["skills"][name], "path": folder, "sha256": after}  # keeps our own keys, such as goal
    record["version"], record["commit"] = version, commit
    record_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return changed


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ref", help="release tag to embed (default: the latest release)")
    ap.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parent.parent)
    a = ap.parse_args(argv)
    repo = json.loads((a.repo_root / check.UPSTREAM_RECORD).read_text(encoding="utf-8"))["repo"]
    api = f"https://api.github.com/repos/{repo}"
    ref = a.ref or json.loads(get(f"{api}/releases/latest"))["tag_name"]
    commit = json.loads(get(f"{api}/commits/{ref}"))["sha"]
    files = read_tarball(get(f"https://codeload.github.com/{repo}/tar.gz/{commit}"))
    changed = apply(a.repo_root, files, ref, commit)
    print(f"{repo} {ref} ({commit[:7]}): {', '.join(changed) + ' changed' if changed else 'no skill changed'}")
    generate_adapters.run(a.repo_root, check=False)
    if changed:
        print("Read the diff before committing: these are instructions agents will follow.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
