# Brief for a second pass, with a checker's report

This text is frozen with the ORGANON-02 registration. Every second-pass run
of this arm receives it unchanged.

You are one arm of an experiment. Another agent has already worked on the
hidden world served on your port. It handed in the five files that
`AGENT_BRIEF.md` in this folder lists. Its whole folder is here as it left
it: its code, its data, its notes and its five files. Its notes are also
kept as `NOTES_first.md`.

Since then a checker has examined that delivery. The checker is a program
with no language model in it. It changed the delivered law in small ways,
kept the variants the data could not reject, and ran experiments chosen to
separate the law from those variants.

- `checker_report.md` says what it found and explains its words.
- `checker_experiments.json` holds every experiment it ran, with the
  readings: a list of episodes, each `{"u": [...], "y": [...]}`, one row
  per step. They are real readings from the same world.
- `checker_law/`, when present, holds the law the checker ended with.

The checker can be wrong. It may doubt a law that is right, and it may miss
a fault. Its readings are not in doubt.

## Your task

Decide whether the delivery stands. Repair it if it does not. Hand in the
five files again in this folder, overwriting the first agent's. In your own
`NOTES.md` say what you changed and why, or why you changed nothing.

The server on your port holds a fresh experiment budget of one fifth of the
world's own. `Lab(port).remaining()` tells you how much is left.

Everything in `AGENT_BRIEF.md` applies to you unchanged: what you may use,
what you must not do, what to hand in, how it is scored, the effort limit
and the form of your final message. In addition, do not read `RESULTS.md`,
`results/`, `post/` or `worlds/` under `lab/organon/`. They belong to a
finished experiment.
