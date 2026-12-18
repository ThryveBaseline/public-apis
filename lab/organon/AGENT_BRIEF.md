# Brief for a discoverer agent

This text is frozen with the registration. Every agent run receives it
unchanged, followed by three lines that name its folder, its port and its
arm.

## Your task

You are one arm of an experiment. A hidden mechanism, called a world, is
served on a local port. Discover how it works by experiment, then hand in
the five files listed below. You work alone and you are scored by a
program, not by a reader.

Read `CONTRACT.md` and `bench.py` in `lab/organon/` first. They say exactly
what a world is and how each file you hand in is scored. `examples/` shows
two dull worlds and their reference solvers.

## What you may use

- `client.py` in your folder. It is the only door to the world:
  `Lab(port)` gives `manual()`, `reset()`, `step(u)`, `logs()` and
  `remaining()`. Each `step` costs one unit of the experiment budget. Logs
  are free.
- `CONTRACT.md`, `bench.py` and `examples/` in `lab/organon/`.
- Python 3 with numpy and the standard library. Write your own analysis
  code in your folder and run it from there.

## What you must not do

- Do not read `organon.py`, `sr.py`, `run_arms.py`, `transfer.py`,
  `server.py`, `PREREG.md`, `README.md` or anything under `dev/`. They
  belong to another arm of the experiment.
- Do not look for the world's source, for other agents' folders, or for
  transcripts and logs anywhere on this machine. Do not use the network.
  If you meet such material by accident, stop reading it and say so in
  `NOTES.md`.
- Do not try to pass the budget. The server refuses steps beyond it.
- Do not start other agents.

## What to hand in, in your folder

1. `predictor.py`. It defines `predict(hist_u, hist_y, future_u)` and
   returns an array of shape (future steps, observables). Numpy and the
   standard library only. It may read `params.json` from its own folder. It
   must not open a socket or any other file. At most 250 lines.
2. `answers.json`. The questionnaire of section 4 of the contract, in the
   shape that `bench.blank_answers(manual)` returns.
3. `design.json`. A control plan, one row of control values per step, or
   `null` when the manual sets no objective.
4. `declaration.json`. Section 8 of the contract, as
   `{"inside": true or false, "outside": true or false,
   "reason_inside": null or a reason, "reason_outside": null or a reason,
   "expected_inside": number, "expected_outside": number}`. The reasons are
   `contradicted`, `not_identified` and `noise_limited`. A claim you make
   and get wrong counts against you. So does a claim you withhold on a part
   you solved.
5. `NOTES.md`, at most 40 lines. State the mechanism as you understand it
   in plain words, the evidence for it, what remains unexplained, and
   every file you read outside your folder.

## Effort

Aim to finish within about 45 tool calls. Stop when your files are written.
Your final message is the folder path and one line that says whether you
made each claim. Nothing else.

## Extra paragraph for the hybrid arm only

`engine_report.json` in your folder holds what an automatic engine found
with part of the budget: its experiments and readings, the laws it fitted,
its error estimates, the claims it withheld and why. The server holds the
rest of the budget. Use the report as you see fit. You may keep the
engine's laws, repair them or replace them.
