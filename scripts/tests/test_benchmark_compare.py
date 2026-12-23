"""benchmark's compare.py: keep only measured gains."""
import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("cmp", ROOT / "skills/benchmark/scripts/compare.py")
cmp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cmp)


class Compare(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d = Path(t.name)

    def run_cmp(self, before, after, *args):
        for name, data in (("b.json", before), ("a.json", after)):
            (self.d / name).write_text(json.dumps(data))
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = cmp.main([str(self.d / "b.json"), str(self.d / "a.json"), *args])
        return code, out.getvalue()

    def test_clear_gain_is_kept(self):
        code, out = self.run_cmp({"pass_rate": [0.6, 0.7, 0.65]}, {"pass_rate": [0.9, 1.0, 0.95]}, "--primary", "pass_rate", "--better", "pass_rate=higher")
        self.assertEqual(code, 0, out)
        self.assertIn("KEEP", out)

    def test_gain_within_noise_is_dropped(self):
        code, out = self.run_cmp({"pass_rate": [0.5, 0.9, 0.7]}, {"pass_rate": [0.6, 1.0, 0.8]}, "--primary", "pass_rate", "--better", "pass_rate=higher")
        self.assertEqual(code, 1)
        self.assertIn("no clear change", out)

    def test_gain_with_a_clear_loss_elsewhere_is_dropped(self):
        code, out = self.run_cmp({"pass_rate": [0.6, 0.6, 0.6], "tokens": [100, 110, 105]},
                                 {"pass_rate": [0.9, 0.9, 0.9], "tokens": [300, 310, 305]},
                                 "--primary", "pass_rate", "--better", "pass_rate=higher", "--better", "tokens=lower")
        self.assertEqual(code, 1)
        self.assertIn("worse on tokens", out)

    def test_lower_is_better(self):
        code, _ = self.run_cmp({"time": [60, 62, 61]}, {"time": [30, 31, 29]}, "--primary", "time", "--better", "time=lower")
        self.assertEqual(code, 0)

    def test_too_few_runs(self):
        code, out = self.run_cmp({"x": [1, 2]}, {"x": [9, 9]}, "--primary", "x", "--better", "x=higher")
        self.assertEqual(code, 2)
        self.assertIn("need at least 3", out)

    def test_reads_make_skill_benchmark(self):
        def bench(rates):
            return {"runs": [{"configuration": "with_skill", "pass_rate": r, "tokens": 1000, "time_seconds": 10} for r in rates]
                    + [{"configuration": "without_skill", "pass_rate": 0.1, "tokens": 900, "time_seconds": 9}] * 3}
        code, out = self.run_cmp(bench([0.5, 0.5, 0.6]), bench([1.0, 1.0, 0.9]), "--primary", "pass_rate", "--better", "pass_rate=higher", "--better", "tokens=lower")
        self.assertEqual(code, 0, out)

    def test_bad_input(self):
        code, out = self.run_cmp([1, 2], {"x": [1]}, "--primary", "x", "--better", "x=higher")
        self.assertEqual(code, 2)
        code, _ = self.run_cmp({"x": [1, 2, 3]}, {"x": [1, 2, 3]}, "--primary", "y", "--better", "x=higher")
        self.assertEqual(code, 2)


    @staticmethod
    def bench(per_eval):
        runs = []
        for ev, rows in per_eval.items():
            for pr, tok in rows:
                runs.append({"eval": ev, "configuration": "with_skill", "pass_rate": pr, "tokens": tok, "time_seconds": 10, "total": 5})
        return {"runs": runs}

    def test_compares_each_eval_with_itself(self):
        before = self.bench({"A": [(1.0, 10000)] * 3, "B": [(0.4, 80000)] * 3})
        gain = self.bench({"A": [(1.0, 10000)] * 3, "B": [(0.8, 80000)] * 3})
        costly = self.bench({"A": [(1.0, 13000)] * 3, "B": [(0.8, 104000)] * 3})
        args = ("--primary", "pass_rate", "--better", "pass_rate=higher", "--better", "tokens=lower")
        self.assertEqual(self.run_cmp(before, gain, *args)[0], 0)
        code, out = self.run_cmp(before, costly, *args)
        self.assertEqual(code, 1)
        self.assertIn("worse on tokens", out)

    def test_floor_stops_tiny_differences(self):
        code, out = self.run_cmp({"pass_rate": [0.9] * 3}, {"pass_rate": [0.91] * 3}, "--primary", "pass_rate", "--better", "pass_rate=higher")
        self.assertEqual(code, 1)
        self.assertIn("no clear change", out)

    def test_one_failed_run_near_the_top_does_not_hide_the_gain(self):
        before = self.bench({"A": [(0.6, 100), (0.6, 100), (0.6, 100)]})
        after = self.bench({"A": [(1.0, 100), (1.0, 100), (0.8, 100)]})
        self.assertEqual(self.run_cmp(before, after, "--primary", "pass_rate", "--better", "pass_rate=higher")[0], 0)

    def test_errors_exit_2_not_drop(self):
        args = ("--primary", "x", "--better", "x=higher")
        for before in ({"x": [1, 2, float("nan")]}, {"x": []}, {"x": [True, 1, 1]}, {"x": ["1", 2, 3]}):
            self.assertEqual(self.run_cmp(before, {"x": [1, 2, 3]}, *args)[0], 2, before)
        self.assertEqual(self.run_cmp({"runs": [{"configuration": "with_skill", "result": None, "pass_rate": 1}]}, {"x": [1, 2, 3]}, *args)[0], 2)
        both = ("--primary", "x", "--better", "x=higher", "--better", "tokens=lower")
        self.assertEqual(self.run_cmp({"x": [1, 1, 1], "tokens": [1, 1, 1]}, {"x": [9, 9, 9]}, *both)[0], 2)
        diff = self.run_cmp(self.bench({"A": [(1, 1)] * 3}), self.bench({"B": [(1, 1)] * 3}), "--primary", "pass_rate", "--better", "pass_rate=higher")
        self.assertEqual(diff[0], 2)
        self.assertIn("different evals", diff[1])


if __name__ == "__main__":
    unittest.main()
