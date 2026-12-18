# ORGANON-02

For now this folder holds a commitment and nothing else.

ORGANON-02 follows ORGANON-01 (`../organon/RESULTS.md`). There, a
language-model agent solved 22 of 24 deliveries on hidden worlds, and the
two it missed were two independent runs that left the same number open
and both claimed the part. A second run of the same kind did not see the
fault. ORGANON-02 asks whether a checker of another kind sees such faults
on fresh, machine-drawn worlds, and whether the agent and the checker
work better as one system than either does alone.

The checker has no language model in it. It changes the delivered law in
small ways, keeps the variants the agent's own experiments cannot reject,
and asks the lab for the experiments that separate the law from them.

## What is committed here

`FREEZE.sha256` lists the SHA-256 of every file of the registration:

- the registration itself, with eleven predictions and the registrant's
  written expectations;
- the development record: what the checker was tuned on, what it got
  wrong there, what was tried and dropped;
- the brief given to the author of the world generator, and the two
  briefs for the second-pass arms;
- the checker (`rival.py`, `repair.py`, `settle.py`), the logging server,
  the scoring and pipeline scripts and the analysis script.

The files are not in the repository yet, because the agents under test
can read it. They are published here, unchanged, when the agent runs have
ended. `sha256sum -c FREEZE.sha256` will then check them.

## Order of events

1. This commitment.
2. The registrant opens the generator and its twelve worlds for the first
   time, validates them, and commits their hashes as `WORLDS.sha256`.
3. Two independent agent runs on each world.
4. The checker on every delivery; a second pass on the deliveries it
   withdraws a claim on.
5. Results, with every file named above.

## Status, 2026-12-18, 15:20 UTC: runs over, results committed by hash

The agent runs, the checker, the second pass and the frozen analysis
have all run. `RESULTS_COMMIT.sha256` holds the SHA-256 of the analysis
output (after the first pass and final), the per-delivery record, the
second-pass scores, the usage rows, the manifest of the first attempt
(the model-change deviation in `DEVIATION_1.md`) and a tar of every
agent folder.

The files and the results stay out of the repository for now: another
lab has asked that no detail of where the checker fails be published
before it commits a world of its own for a second test set. They are
published unchanged once it has committed, or once the owner says
otherwise; `sha256sum -c` against both hash lists will then check them.
One file, the usage rows, names the agent model kind; it will be
published with that field replaced by a neutral label, beside the hash
of the original.

A search of all 33 agent folders for the name of the folder that held
the worlds and the checker found it in 0 files.

## Status, 2026-12-18, 16:40 UTC: published

The other lab released the hold without committing a world, so the files and the results are
now here: the registration and checker in `frozen/`, the worlds in `worlds/`, the harness in
`harness/`, and everything the runs produced in `results/`. `RESULTS.md` reports them and says
how to check every hash. Five of the seven committed result files are published unchanged. Two
are published redacted, with both hashes in `results/REDACTIONS.txt`: the usage rows (model
field) and the agent folders (this machine's working path, in 21 files).

Correction to the status above: "all 33 agent folders" should read "all 32 agent folders and one
empty folder that a second-pass agent made beside its own" (`RESULTS.md` §5.4 and §5.5).
