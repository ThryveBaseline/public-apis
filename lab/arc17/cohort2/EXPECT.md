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
