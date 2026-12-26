# make-skill: tests pending under #92 and #95

Changed:
- `judge.py` grades each batch of judged assertions twice, and an assertion its two passes disagree on is UNSETTLED for a hand grade (#92).
- `run_evals.py --grade-only` lists every result a regrade changed; `testing.md` adds the rule for grader changes (#93).
- Every case has a `"role"`; `record_results.py` records per-case gaps and `discriminating_gap`; a new discriminating case, `plugin-not-a-copy-skill` (graded as `needs-a-plugin` via `"form"`), needs its first runs (#95).

Delete this file when the next round's results are recorded.
