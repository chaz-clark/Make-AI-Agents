# make-skill: tests pending under #85

Changed: the runner flags and reports runs cut off by their time limit, and a case can set its own `"timeout"` (the rebuild case, whose agent runs its own tests, gets 2700 s after hitting 900 s in 6 of 9 runs, and 120 turns via a case `"max_turns"`); step 7 says how to wait for test runs that outlast a shell command's time limit: start them in the background, then wait in the foreground with a short repeated wait-and-check until the runner's last line. A background task, a scheduled wake-up or a promise to record later isn't waiting (#85).

A quick check of `rebuild-add-source-doc` ran before merge; #85's done-when needs two batched rounds. Delete this file when the first round's results are recorded.
