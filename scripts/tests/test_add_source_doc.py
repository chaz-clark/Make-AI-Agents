"""Tests for the add-source-doc skill's index update (no network)."""
import importlib.util
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    "add_source_doc", ROOT / "skills" / "add-source-doc" / "scripts" / "add_source_doc.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

INDEX = """---
description: Lookup table of the 7 cached platform docs.
last_updated: 2026-01-01
facts:
  - id: amazon_one
    platform: Amazon
    source_url: https://example.com/v/7/one

provenance:
  - all 7 cached docs
metadata:
  facts_count: 7
---

The 7 entries are listed above.

### Amazon (1 docs)

- `amazon_one`: one

Total: **7 docs**.
"""


class UpdateIndex(unittest.TestCase):
    def add(self, platform):
        return mod.update_index(INDEX, "new_doc", platform, "kw", "https://example.com/new", 8, "2026-12-21")

    def test_every_count_changes_but_urls_do_not(self):
        out = self.add("Amazon")
        self.assertIn("https://example.com/v/7/one", out)
        self.assertEqual(re.findall(r"\b7\b", out.replace("/v/7/", "")), [])
        self.assertIn("### Amazon (2 docs)", out)
        self.assertIn("last_updated: 2026-12-21", out)

    def test_row_and_summary_line_added(self):
        out = self.add("Amazon")
        self.assertLess(out.index("- id: new_doc"), out.index("provenance:"))
        self.assertIn("- `amazon_one`: one\n- `new_doc`: kw\n", out)

    def test_new_platform_gets_a_heading(self):
        self.assertIn("### Kiro (1 docs)\n\n- `new_doc`: kw\n", self.add("Kiro"))


class LooksWrong(unittest.TestCase):
    def test_short_stub_and_placeholder_pages_are_flagged(self):
        good = "real text " * 200
        self.assertEqual(mod.problems(good), [])
        self.assertTrue(mod.problems("short"))
        self.assertTrue(mod.problems(good + "\nYou're being redirected"))
        self.assertTrue(mod.problems(good + "\n<CompatibleClients />\n"))


if __name__ == "__main__":
    unittest.main()
