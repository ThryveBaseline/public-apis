# A configuration controller that learns from evidence

One model, several configurations of it: plain, with an internal loop, with an external tool, with both. This
module decides how far to trust each configuration on the next item, from what earlier items revealed. It is
one file, `controller.py`, and needs only Python's standard library.

It comes out of the ARC series in this repository (`lab/arc04` to `lab/arc11`), where the same rules are tested
on small trained models with exact answers. ARC-11 (`lab/arc11/PREREG.md`) is the registered test of this file.

## The contract

1. **Feedback timing.** A decision uses only feedback reported before it. Every call goes into a ledger, and
   replaying any prefix of the ledger reproduces every decision in it.
2. **Announced states.** The caller passes what the system says about itself at decision time, for example a
   tool's own state: silent, confident, contradicted, abstaining. Records are kept per state.
3. **Declared versions.** A change of a configuration's implementation is declared by the caller. It is never
   inferred. The policy is `carry` (keep the record), `restart` (start a new one) or `hedge` (keep both and let
   the evidence choose). Under `hedge` there is one question per configuration, "does the new version behave as
   the old one did?", and outcomes in any state help to answer it. Nothing is deleted: the ledger holds the old
   record and the declaration that ended it.
4. **Comparisons, not accounts.** No call clears one configuration's losses while the others keep theirs. In
   ARC-10's review that rule scored 0.355 against 0.299 for restarting the whole comparison.
5. **Cost.** Calls can carry seconds. Totals are kept per configuration, and a price per second can be charged
   against a configuration's expected success.

## Two modes

**`Selection`: one configuration answers, or none does.** This is the mode for a local model, where running
every configuration on every item costs several times as much. The outcome of an item is success or failure,
and often it is never checked at all.

```python
from controller import Selection

ctrl = Selection(["plain", "loop", "tool", "tool+loop"], thompson=True, seed=0, floor=0.3, probe=0.1)
config = ctrl.decide(state)             # a configuration, or None: abstain
ctrl.report(state, config, success, seconds=41.2)   # success=None when the answer was never checked
ctrl.declare_change("tool", version=2, policy="hedge")
```

- `floor`: abstain when no configuration could plausibly reach it in this state, that is, when expected success
  plus two standard deviations is below it. An unknown state is answered, not refused.
- `probe`: the share of below-floor items answered anyway, so that an abstaining state keeps a live record.
- `thompson=True` explores by sampling; `False` always takes the highest expected success.
- `decide(state, exclude=[...])` supports a second attempt: pass what the first run announced as part of the
  state, and exclude the configuration that has already run.

**`Mixture`: every configuration answers and gives probabilities.** An episode is cut into segments by announced
structural changes (`restart=True`). Inside a segment the weights are an exact Bayesian mixture. `memory=True`
learns each segment's starting weights across episodes, from the state the segment starts in. `Hedged` runs a
carried and a restarted memory side by side across a declared change.

## Checks

`python3 -s test_controller.py` runs 28 deterministic checks. Among them:

- Mixture weights equal the exact posterior, and the loss on revealed outcomes stays within ln C of the best
  configuration (largest excess over 300 random runs: 1.386 with four configurations). With a learned prior,
  every segment stays within ln(1 / prior).
- A prefix of the ledger replays to the same weights and the same decisions, whatever feedback comes later.
- `Hedged` stays within ln 2 of the better of carry and restart (largest excess over 120 runs: 0.693).
- After 90 successes in 100 and then a declared change followed by three failures, the expected success is
  0.867 under `carry`, 0.200 under `restart` and 0.204 under `hedge`. If the new version behaves like the old
  one, `hedge` returns to the old record (0.889 after 20 items at 90%).
- After a hedged change, three failures in one state lower the expected success in another state from 0.647 to
  0.502, with no outcome there.
- Abstention needs evidence. A new state is answered. After four failures of every configuration the upper bound
  falls to 0.448 and a floor of 0.5 withholds.
- With a floor of 0.3 the controller abstains on 90% of items in a state where every configuration succeeds
  10% of the time, and keeps answering elsewhere.

`python3 -s example.py` is a worked example with made-up success rates: four configurations, three tool states
and a tool that breaks half way.

## How much evidence a comparison needs

`python3 -s samplesize.py` prints these.

| Comparison | Result |
|---|---|
| 2 of 8 against 7 of 8, unpaired exact test | p = 0.041 |
| The same eight cases paired, 5 fixed and 0 broken | p = 0.062 |
| 7 of 8 against 7 of 8 | p = 1.0: eight cases cannot rank these two |
| Cases per configuration to tell 0.5 from 0.7 (80% power) | 93 |
| Cases per configuration to tell 0.7 from 0.8 | 294 |
| Cases per configuration to tell 0.875 from 0.95 | 222 |

The controller itself, choosing between two configurations in one state:

| Success rates | Graded items until it settles on the better one |
|---|---|
| 0.25 against 0.875 | 13 |
| 0.5 against 0.7 | 487 |
| 0.7 against 0.8 | more than 580 |

A gap as large as plain against tool is learned in about a dozen graded items. A gap of 0.1 between two good
configurations takes hundreds, and an eight-case pilot says nothing about it.
