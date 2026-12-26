# make-skill: tests pending under #102

Changed: `spot_check.py compare` leaves a result still UNSETTLED out of the agreement rate and lists it with the blind grade, and takes `--hand-grades` so the blind grader is compared against the grades as they will be recorded (#102). `references/testing.md` says so. The skill's instructions for building a skill are unchanged.

Before merge, the record-lesson round's spot check (#101) was replayed: 18/19 before, 18/18 with the UNSETTLED result left out, 19/19 with the hand grades. Delete this file when the next round's results are recorded.
