# make-plugin: tests pending under #90

Changed: step 1 opens by telling a user who asked for something else, such as a new skill, that they need a plugin and why (#90). In both #85 rounds, `make-skill`'s `needs-a-plugin` run 3 went straight to `make-plugin` and never said so.

A quick check of `make-skill`'s `needs-a-plugin` ran before merge. #90's done-when needs one batched round in which it scores 6/6 on every run, with `make-plugin`'s own tests holding. Delete this file when `make-plugin`'s next round is recorded.
