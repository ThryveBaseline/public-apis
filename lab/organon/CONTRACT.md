# ORGANON world contract, version 1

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
