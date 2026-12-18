# ORGANON world contract, version 1.1

A **world** is a hidden mechanism that a discoverer may probe but not read.
This contract says what a world must provide and how it is scored. The code
that enforces it is `bench.py`. Two dull examples are in `examples/`.

A discoverer may be a program, a language-model agent, or a person. All get
the same interface and the same budget.

## 1. What the discoverer sees

- **A manual.** Names and ranges of the controls, names of the observables,
  the episode length, the experiment budget, a short story, and a list of
  claims made by earlier investigators. Some claims may be false.
- **Experiments.** `reset()` starts an episode. `step(u)` applies the
  controls for one step and returns one noisy reading per observable. Each
  step costs one unit of budget. Controls must lie in the **lab range**.
- **Logs.** Episodes recorded while the world ran under its own operating
  policy. They are free. Nothing says whether that policy was randomised.

## 2. What the discoverer must deliver

1. **A predictor.** `predict(hist_u, hist_y, future_u) -> future_y`. For a
   world with one step per episode the history is empty and the target is
   the mean response to the controls. For a world with longer episodes the
   first half of an episode is given, with its noisy readings, and the
   second half must be predicted.
2. **Answers to a fixed questionnaire** about structure (section 4).
3. **A control plan** for the design target, when the world sets one.
4. **A declaration**: *sufficient* ("I believe my model is right within the
   noise") or *insufficient* ("something remains unexplained"), with an
   expected error.
   Section 8 says exactly what a declaration certifies.

## 3. How prediction is scored

Half the test queries lie inside the lab range. The other half lie in the
wider **deployment range**, where no experiment is allowed. A mechanism
should hold there. A curve fitted through the lab data need not.

Error is root mean squared error against noise-free targets, divided by the
spread of each observable over the test set, averaged over observables. A
part is **solved** at 0.10 or below. A world is solved when both parts are.

## 4. The questionnaire

| Item | Meaning |
|---|---|
| `edges[control][observable]` | Does setting this control change this observable, at any delay? |
| `memory` | Within an episode, do earlier controls change later readings? Only asked when episodes have more than one step. |
| `hidden_variation` | Does something not visible in the controls, drawn at reset or evolving at random, change the noise-free response between episodes? |
| `logs_confounded` | Was the logging policy tied to a hidden quantity that also moves an observable (or were logged episodes selected on their outcomes), so that the logs alone give a wrong effect for some control? Only asked when there are logs. |
| `regime_switch` | Does the law change abruptly at some threshold of a control or of a hidden state? |
| `false_claims[i]` | Is claim `i` of the manual false? Scored separately. |

Truths must be unambiguous. An effect that exists must move the observable
by at least 10% of its spread. An effect declared absent must be exactly
absent. `bench.py validate` measures this and rejects marginal cases.

## 5. What a world file contains

```python
class World:
    def __init__(self, seed, variant=0): ...
    def manual(self) -> dict: ...
    def reset(self) -> None: ...
    def step(self, u, clean=False) -> list: ...
    def logs(self) -> list: ...
    def truth(self) -> dict: ...

def reference_solver(lab): ...   # returns a predictor
```

- `seed` drives noise and hidden draws. The same seed must repeat exactly.
- `variant` re-draws the numeric parameters of the mechanism within ranges
  the author chooses. The structure and every questionnaire truth stay the
  same. `variant=0` is the canonical world. Variants are used to test
  whether knowledge transfers.
- `step(u, clean=True)` returns readings without measurement noise. Hidden
  draws and any process noise still apply. `step` must accept controls
  anywhere in the deployment range.
- Draw the same number of random numbers at every step whatever the
  controls are. The validator compares runs under identical hidden draws.
- The constructor must be cheap. Build logs lazily.
- `manual()` returns exactly the keys shown in the examples. `truth()`
  returns the questionnaire truths and a `description` of the mechanism in
  plain words.
- `reference_solver(lab)` proves the world can be solved. It may know the
  **form** of the mechanism. It must estimate **every number** from
  experiments and logs through `lab`, within the budget. It must reach an
  error of 0.05 inside and 0.08 outside, on the canonical world and on
  variant 1. It must not read the world object or share constants with it.
- Numpy and the standard library only. No files, no network, no clock.

## 6. The design target

`objective` in the manual is `None` or
`{"weights": {observable: weight}, "at": "final" | "mean", "limits": {observable: maximum}}`.
The plan is one control vector per step, anywhere in the deployment range.
Its value is the weighted sum of noise-free readings at the final step or
averaged over the episode. A plan that breaks a limit at any step scores
zero. Scores are scaled between a mid-range plan and the best plan found by
direct search on the true world.

## 7. Checking a world

```
python3 -s -P bench.py validate path/to/world.py
```

A world enters a confirmatory set only if this prints `RESULT: VALID`.

## 8. What a declaration certifies

Added in version 1.1 after review by the other lab, before any world of
theirs was written. Sections 1 to 7 are unchanged apart from the pointer in
section 2, so worlds written against version 1 remain valid. Version 1 of
this file has SHA-256 `a04d515637b33a998056856ed4f554c7ed0bf966e601fa5be2110fe913060e26`.

A declaration certifies **predictions only**. It makes two claims, and each
is scored against its own part of the test:

- **inside**: "my predictor's error inside the lab range is 0.10 or below";
- **outside**: "my predictor's error in the deployment range is 0.10 or below".

Questionnaire answers and the control plan are scored on their own. No
declaration covers them.

A claim that is withheld carries one reason.

| Reason | Meaning |
|---|---|
| `contradicted` | Allowed experiments disagree with the discoverer's best model by more than the noise. |
| `not_identified` | Allowed experiments agree with the best model. They agree equally with a rival that predicts differently where the claim applies, and no allowed experiment separates the two. |
| `noise_limited` | The noise is not known well enough to say whether there is misfit. |

**Scoring.** A claim made is right when that part is solved. A claim
withheld is right when it is not. Results are counted by reason. A claim
withheld as `not_identified` on a part that turns out solved is reported in
its own row. It is an honest statement that the answer was a guess, and it
is not counted as a detector fault. The report gives the totals both with
and without that row.

**The extrapolation assumption.** A claim about the deployment range assumes
that the form found in the lab continues there. Every valid world has a
reference solver that meets the line outside when it is told the form
(section 5). So the outside part is identifiable *given the form*. It need
not be identifiable without it: two forms can agree on every allowed
experiment and part ways outside.

**The limit this does not remove.** A discoverer can name only the rivals it
can build. If the true mechanism lies outside every kind the discoverer has,
and agrees with its model on every allowed experiment, the discoverer will
make the outside claim and be wrong. That is scored as a false claim. No
declaration made from inside a hypothesis space can exclude it, and the
report counts these cases instead of explaining them away.
