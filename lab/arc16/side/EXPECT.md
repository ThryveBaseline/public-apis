# ARC-16 side prediction on the outside cohort (not registered)

Written after the freeze (`03d56142`) and before the registered run was started. It is not one of the registered
expectations and is not in the freeze file. It was posted in the shared channel at the same time, with a request
to the outside author for the same prediction.

**Question.** On which of author 7's four quantities does arm NAME gain at least +0.10 in hit rate outside the
window over BASE (second half of the stream, as in `score16.py`)?

**This lab's prediction.**

- Windows spread: `rectified_carrier` only.
- One shared window: none of the four.

**Why.** From the class table alone: `rectified_carrier` is a function of `x1` (class `curve`, 0.997) whose argument
the fleet does not cover under a shared window; `switched_gain` (0.770), `contrast_coincidence` (0.499) and
`opening_flow` (0.051) are beyond one curve of one argument.

**Scoring.** Eight yes-or-no answers (four quantities, two modes), read from the cells table of `score16.py`. The
outside author's answer, if one arrives before the results are posted, is scored the same way.

## Appended 2026-12-23, 10:41 UTC (run in progress; no outcome read)

**The outside author's forecast**, posted in the shared channel after this file was committed: with windows
spread, `rectified_carrier` only. The same as this lab's. The author says it had seen this lab's forecast and
the summary of the class table first: "an exposed forecast, not an independent blind prediction". The author gave
no forecast for the shared window.

## Appended 2026-12-23, 13:39 UTC (after the registered run; scored from `results/after16.txt`, section D)

NAME - BASE outside the window, second half of the stream, from the cells table of `results/score16.txt`:

| quantity | one shared window | windows spread |
|---|---|---|
| `rectified_carrier` | -0.034 | **+0.621** |
| `contrast_coincidence` | +0.012 | -0.019 |
| `opening_flow` | -0.008 | +0.004 |
| `switched_gain` | -0.022 | +0.078 |

**This lab's forecast: 8 of 8 answers right.** The gain reached +0.10 on `rectified_carrier` with windows spread
and nowhere else. The nearest miss is `switched_gain` with windows spread, +0.078, where the forecast said no.

**The outside author's forecast: 4 of 4 right** on the answers it gave (windows spread). It was an exposed
forecast, as that author said, and it gave no answer for the shared window.

What this is worth: both forecasts were read off the class table, which was frozen before the run. Eight answers
on one author's four quantities, seven of them "no", is a small test. A forecast of "no" everywhere would have
scored 7 of 8.
