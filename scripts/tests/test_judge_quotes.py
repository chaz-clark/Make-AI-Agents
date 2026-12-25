"""The judge's quote check (#77): a pass needs its quote in the text it was judged against.
A quote the judge shortens with "..." counts when each piece is there, in order.

Run: uv run --with pyyaml python -m unittest discover -s scripts/tests
"""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "skills" / "make-skill" / "scripts"))
import judge  # noqa: E402

TEXT = ("- **Hard enforcement:** do you want PRs blocked when they have no entry? That would be a CI check. "
        "[Start with the rule. Add the check if agents still miss it.]")


def answer(quote: str, passed: bool = True):
    return lambda _prompt: json.dumps([{"n": 1, "reason": "r", "passed": passed, "quote": quote}])


class Quotes(unittest.TestCase):
    def test_an_elided_quote_whose_pieces_appear_in_order_passes(self):
        for dots in ("...", "\u2026"):
            q = f"Hard enforcement:** do you want PRs blocked{dots} [Start with the rule. Add the check"
            [r] = judge.judge_many(["a"], TEXT, answer(q))
            self.assertTrue(r["passed"], (dots, r))

    def test_pieces_out_of_order_or_missing_stay_unsettled(self):
        for q in ("Start with the rule ... Hard enforcement",
                  "Hard enforcement ... add a hook right now",
                  "...", " ... ... "):
            [r] = judge.judge_many(["a"], TEXT, answer(q))
            self.assertFalse(r["passed"], q)
            self.assertTrue(r["evidence"].startswith(judge.UNSETTLED), q)

    def test_unsettled_says_the_text_not_the_reply(self):
        # settle() judges some claims against a written file, not the reply
        [r] = judge.judge_many(["a"], TEXT, answer("nowhere in it"))
        self.assertIn("not in the text it was judged against", r["evidence"])

    def test_a_whole_quote_and_a_fail_are_unchanged(self):
        [r] = judge.judge_many(["a"], TEXT, answer("That would be a CI check."))
        self.assertTrue(r["passed"])
        [r] = judge.judge_many(["a"], TEXT, answer("", passed=False))
        self.assertFalse(r["passed"])
        self.assertFalse(r["evidence"].startswith(judge.UNSETTLED))


if __name__ == "__main__":
    unittest.main()
