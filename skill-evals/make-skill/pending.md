# make-skill: tests pending under #77 and #79

Changed: the judge's quote check accepts a quote shortened with "..." when each piece is in the text, in order, and its UNSETTLED message names the text it was judged against, not always the reply (#77). New `run_evals.py --check-judged` (`judged_coverage()`), which finds judge-graded assertions not declared under `"judged"` before any test runs, and `check.py` runs it for every skill (#79). The testing guide says to run it before a round.

The skill's instructions are unchanged apart from that guide line; runs in the next batched round. Delete this file when that round's results are recorded.
