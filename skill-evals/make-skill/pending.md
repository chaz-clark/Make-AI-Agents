# make-skill: tests pending under #92

Changed: `judge.py` grades each batch of judged assertions twice, and an assertion its two passes disagree on is UNSETTLED for a hand grade (#92); `references/testing.md` says so. The skill's instructions are unchanged.

Before merge, one saved round was regraded with the change to measure the disagreements and the extra cost. Delete this file when the next round's results are recorded.
