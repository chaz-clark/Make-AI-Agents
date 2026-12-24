# make-skill: tests pending under #68 and #67

Changed: the description covers setting something up so agents stop forgetting a step, with a trigger query (#68); step 7 waits for every test run before replying (#68); `record_results.py --reuse-triggers` and the quick check before a full round; code-first grading (#67): `scripts/checks.py`, `judge_many`/`settle` (one judge call per text), judged assertions declared in `evals.json`, and `report.md` from the runner.

Runs in the next batched round with `make-agent` (#65). Delete this file when that round's results are recorded.
