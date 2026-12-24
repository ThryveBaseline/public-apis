# Check of a registration before it is frozen

You are checking a pre-registration of an experiment (called ARC-18) before its author freezes it. Work only
inside this folder. Do not read or write anything outside it, do not use the network, and do not change
anything under `arc18/` (copy what you need into `work/`). Datasets under `data/` are public data files:
treat them as data, and run any Python that reads them with `python3 -I` or `python3 -s -B` from `work/`.
numpy and pandas are available; scipy and the like are not. The machine has 4 processors: run at most two
jobs at a time, with `OPENBLAS_NUM_THREADS=1`, and remove `__pycache__` folders you create.

## What is here

| path | what |
|---|---|
| `arc18/` | the registration as it would be frozen: `PREREG.md` (the text; `@@WRITTEN@@` is a placeholder for the time of freezing), the code, the briefs for the people who will choose datasets, and `dev/` (the development record: `README.md`, two earlier audits with the author's answers, four rehearsals, small checks) |
| `arc17/` | frozen files of an earlier experiment that the code imports unchanged |
| `data/` | the five development panels with several inputs and two one-input datasets |
| `rehearsal_out/` | the raw outputs of the last rehearsal (the run that `arc18/dev/rehearsal/` reports), made by `arc18/run18.sh` with the exclusion list emptied; `pool_one.csv`, `pool_multi.csv` are its candidate lists |
| `code_changes_since_second_audit.diff` | every change to the code since the second audit read it (`arc18/dev/audit2/arc18/` is the code as that audit saw it) |
| `work/` | yours |

## What to check

The second audit (`arc18/dev/audit2/AUDIT2.md`) found faults; the author changed the code in answer
(`arc18/dev/audit2/ANSWERS.md`) and nobody has read those changes since. Then the text was rewritten.

1. **The code changed since the second audit.** Read the diff and the functions it touches. Is each change
   what the text and the answers say it is, and is it right? In particular:
   - `fleet18.both` and `fleet18.tool`: three starts for every candidate, five for the straight line, the
     move of the line, the second choice by the evidence with each left-out system's level left free
     (`evaluate(..., free=True)`: is that the right density of the left-out window when its own level is
     unknown?), the reuse of one fit when both choices agree, what the record (`info`) says;
   - `real18.gamm`: the sums rewritten as matrix products (`arc18/dev/checks/real18_before_matrix_products.py`
     is the version before): the same arithmetic? its three starts; its grid;
   - `real18.run` and `real18.cell`: the sharing of one set of fits between T18 and T18f, and between the
     controls T18n and T18fn, through `memo`. Can anything leak between forms that should not share, or
     between cells? Does the chooser's refit ever see the memo?
   - `real18.rc` through `fleet18.straight`; `planted18.py` world `additive3` and check h;
   - `analyse18.py`: expectations B16 and B17, the rule for a control cell in which the control failed,
     the record of the fits; `build_pool18.py`: the reading of an answer.
2. **The text against the code and the outputs.** `arc18/PREREG.md` and `arc18/dev/README.md`. Every figure
   that the text gives for the last rehearsal should be in `arc18/dev/rehearsal/analysis18.txt`, the logs
   beside it, `rehearsal_out/`, or `arc18/dev/checks/*_out.txt`; every figure quoted from an audit should be
   in that audit's report. Every statement of section 4 (design), 5 (verdict rules) and 6 (the table of
   probabilities against `PROB` in `analyse18.py`) should be what the code does. Recompute what you can
   from `rehearsal_out/` rather than trusting the analysis file.
3. **Claims.** Anything the text says that its evidence does not carry, anything a reader would be misled
   by, any limit that is missing.

## What to hand back

Write `CHECK3.md` in this folder. For each finding: a grade (A: could change a registered verdict or makes
a registered statement false; B: a real fault that would not; C: wording or small), where it is (file and
function or section), what is wrong, **the witness** (a command you ran and what it printed, or the two
passages that disagree, quoted), and the smallest fix. Put the A findings first. Then a short list of what
you checked and found sound, with how you checked it. Do not report a suspicion without a witness: say
instead what you could not check. Keep scripts you write in `work/`.

Time: about 40 minutes of work. A single cell of the several-input harness takes from 20 s (Grunfeld) to
6 minutes (Produc); the whole rehearsal takes 40 minutes on four processes, so do not re-run it; re-run
single cells or forms where a witness needs one.
