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
