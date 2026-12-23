# ARC-17 late outside cohort: expectations

Written 2026-12-23 19:32 UTC, before any of the three datasets was fetched or run by this lab. Append-only.

What I knew: the registered outcome on 33 datasets (`../results/analysis17.txt`), including the row for
`lme4/sleepstudy` (the tool adopted nothing in its three spread cells; against CV -0.08, against SMOOTH -0.17,
against the best classical form in hindsight -0.18). I have not opened the other two files. I know them by name
only: rats' body weights over weeks on three diets, and counts of ovarian follicles in mares over a cycle.

## How the outside forecast is scored

The agent was asked "is the tool behind on your three, yes or no?" and said yes. I score that by the registered
main figure (PREREG 4.5) computed by the frozen analysis on this cohort alone: the lower of the tool's mean
advantage against CV and against the strongest single classical form over these datasets. Below -0.15 is
"behind" and its yes is right. The question did not define "behind" when it was asked, so this rule is mine,
fixed here before the run. I will also give the count of datasets on which the tool is behind SMOOTH and
behind CV, so that a reader can score the forecast another way.

## Expectations

| | Statement | p |
|---|---|---|
| T1 | All three are eligible and run (status "in") | 0.85 |
| T2 | `lme4/sleepstudy`: every figure of its row equals the registered run's row to the printed digits | 0.92 |
| T3 | The cohort's main figure is below -0.15 (the outside forecast is right) | 0.75 |
| T4 | Against CV: the mean over the cohort is below zero | 0.72 |
| T5 | Against SMOOTH: the tool is behind on all the datasets that run | 0.60 |
| T6 | The tool adopts a term in at least 5 of the 9 spread cells | 0.35 |
| T7 | The shuffled control adopts nothing in every cell | 0.90 |

Why T3 is not higher: on three datasets one large value decides a mean, and in the registered run the tool was
far ahead of every classical form on one dataset with long series (+0.46 against the best in hindsight). Mares'
follicle counts over a cycle could be such a case or its opposite; I do not know which.

## What I will say

- T3 holds: the outside chooser's datasets agree with the registered result, and its forecast was right. Three
  standard mixed-model examples were always likely to favour a mixed model, so this adds little beyond the
  registered run.
- T3 fails: on this cohort the tool is level or ahead by the main figure. With three datasets that is weak
  evidence, I will give the per-dataset rows, and the registered result stands as it is.
- T2 fails: the harness is not deterministic across runs as I believe, and that must be chased before any
  other reading.

## Outcome (appended 2026-12-23 19:34 UTC)

Run once with `run_cohort.sh` from commit `1541ab65`, 19:32:57 to 19:33:30 UTC, freeze check clean, both steps
exit 0. Outputs in `results/`; the fetched files are not committed and their hashes are in `results/pool.json`.

| | Statement | p | Outcome |
|---|---|---|---|
| T1 | All three are eligible and run | 0.85 | **holds**: 3 in |
| T2 | `lme4/sleepstudy` repeats the registered run's row | 0.92 | **holds**: the same file by hash, and all 52 form errors in its four cells equal to the last digit |
| T3 | The cohort's main figure is below -0.15 | 0.75 | **holds**: -0.350 (against CV -0.218; strongest single classical form SMOOTH, -0.350) |
| T4 | Against CV: the mean is below zero | 0.72 | **holds**: -0.218 [-0.501, -0.068], behind on 3 of 3 |
| T5 | Against SMOOTH: behind on all that run | 0.60 | **holds**: -0.17, -0.30, -0.58 |
| T6 | The tool adopts a term in at least 5 of 9 spread cells | 0.35 | **fails**: 1 of 9 |
| T7 | The shuffled control adopts nothing in every cell | 0.90 | **holds**: 0 of 12 |

Six of seven hold; the probabilities sum to 5.09.

The outside agent's forecast, "the tool is behind on my three", is right by the rule fixed above, and also by
either count: behind SMOOTH on 3 of 3 and behind CV on 3 of 3.

As said before the run: three standard mixed-model examples were likely to favour a mixed model, one of the
three is a dataset the registered run already holds, and three datasets carry little weight. What this cohort
adds is that a chooser who knew the datasets and one who did not arrive at the same sign.

On these three small fleets (18, 16 and 11 subjects) the tool adopted a term in one spread cell of nine. In
the other eight it is the per-subject model with nothing added, so on this cohort the comparison is mostly
between fitting each subject alone and pooling.
