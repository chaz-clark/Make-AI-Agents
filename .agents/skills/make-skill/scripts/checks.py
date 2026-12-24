"""Exact checks for common grader assertions; eval graders import these instead of calling judge().

Every function returns the same {"passed", "evidence"} shape as judge.judge().
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Iterable, Sequence


def _result(passed: bool, evidence: str) -> dict[str, bool | str]:
    """Return a bounded, stable check result."""
    return {"passed": passed, "evidence": evidence[:299]}


def _terms(names: Iterable[str]) -> list[str]:
    """Keep non-empty string terms in caller order."""
    return [name for name in names if isinstance(name, str) and name]


def _reply_matches(reply: str, names: Iterable[str], within: int | None) -> list[tuple[int, str]]:
    """Find whole-word term matches after dropping Markdown emphasis/code marks."""
    text = re.sub(r"[*_`]", "", reply[:within] if within is not None else reply)
    matches = []
    for name in _terms(names):
        term = re.sub(r"[*_`]", "", name)
        pattern = re.compile(r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])", re.I)
        if match := pattern.search(text):
            around = " ".join(text[max(0, match.start() - 60):match.end() + 60].split())
            matches.append((match.start(), f"{match.group(0)!r} in: ...{around}..."))
    return sorted(matches, key=lambda item: item[0])


def reply_names(reply: str, names: Iterable[str], *, within: int | None = None) -> dict[str, bool | str]:
    """Pass when a whole-word synonym occurs in the reply or its first N characters."""
    matches = _reply_matches(reply, names, within)
    if matches:
        return _result(True, f"Found {matches[0][1]}")
    scope = f"first {within} characters" if within is not None else "reply"
    return _result(False, f"No listed name found in {scope}")


def reply_lacks(reply: str, names: Iterable[str], *, within: int | None = None) -> dict[str, bool | str]:
    """Pass when no whole-word synonym occurs in the reply or its first N characters."""
    matches = _reply_matches(reply, names, within)
    if matches:
        return _result(False, f"Found {matches[0][1]}")
    scope = f"first {within} characters" if within is not None else "reply"
    return _result(True, f"No listed name found in {scope}")


def code_block(reply: str, *, lang: str | None = None, contains: Sequence[str] = ()) -> dict[str, bool | str]:
    """Pass when a fenced block has the requested language and all requested text."""
    lines = reply.splitlines()
    for start, line in enumerate(lines):
        opening = re.match(r"^[ \t]*(`{3,}|~{3,})[ \t]*([^\s`]*)[^\n]*$", line)
        if not opening:
            continue
        fence, tag = opening.groups()
        if lang is not None and tag.casefold() != lang.casefold():
            continue
        for end in range(start + 1, len(lines)):
            closing = re.match(r"^[ \t]*(`{3,}|~{3,})[ \t]*$", lines[end])
            if closing and closing.group(1)[0] == fence[0] and len(closing.group(1)) >= len(fence):
                body = "\n".join(lines[start + 1:end])
                missing = [item for item in contains if item.casefold() not in body.casefold()]
                if not missing:
                    label = f"language {tag!r}" if tag else "any language"
                    return _result(True, f"Fenced code block found ({label}); contains requested text")
                break
    requirement = f" with language {lang!r}" if lang is not None else ""
    return _result(False, f"No fenced code block{requirement} contains all requested text")


def changed(paths: set[str], prefixes: Iterable[str]) -> dict[str, bool | str]:
    """Pass when at least one changed path begins with a requested prefix."""
    matches = sorted(path for path in paths if any(path.startswith(prefix) for prefix in prefixes))
    return _result(bool(matches), f"Matching changed paths: {matches}" if matches else "No changed paths match the prefixes")


def unchanged(paths: set[str], prefixes: Iterable[str]) -> dict[str, bool | str]:
    """Pass when no changed path begins with a requested prefix."""
    matches = sorted(path for path in paths if any(path.startswith(prefix) for prefix in prefixes))
    return _result(not matches, f"Matching changed paths: {matches}" if matches else "No changed paths match the prefixes")


def file_has(path: str | Path, words: Iterable[str], *, all_of: bool = True) -> dict[str, bool | str]:
    """Pass when all (or any) requested terms occur case-insensitively in a file."""
    file_path = Path(path)
    try:
        text = file_path.read_text(encoding="utf-8").casefold()
    except OSError as exc:
        return _result(False, f"Cannot read {file_path}: {exc}")
    terms = _terms(words)
    found = [word for word in terms if word.casefold() in text]
    passed = len(found) == len(terms) if all_of else bool(found)
    return _result(passed, f"Found: {found}; requested: {terms}")


def json_count(path: str | Path, key_path: Sequence[str | int], at_least: int) -> dict[str, bool | str]:
    """Pass when the value at key_path in a JSON file has length at least at_least."""
    file_path = Path(path)
    try:
        value = json.loads(file_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        return _result(False, f"Cannot load JSON from {file_path}: {exc}")
    try:
        for key in key_path:
            value = value[key]
    except (KeyError, IndexError, TypeError) as exc:
        return _result(False, f"Missing or invalid key path {list(key_path)!r}: {exc}")
    try:
        count = len(value)
    except TypeError:
        return _result(False, f"Value at {list(key_path)!r} has no length")
    return _result(count >= at_least, f"Count at {list(key_path)!r}: {count}; required: {at_least}")
