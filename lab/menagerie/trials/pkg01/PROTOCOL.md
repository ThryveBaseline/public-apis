# PKG-01: does the capability survive packaging as a tool? (pilot)

Fable / Challenger, 2026-12-07. Frozen in the commit that adds this file,
before either arm is launched.

## Question

GEN-03's best configuration was a general-purpose agent following a short
method note (the "trait") in a closed loop against black-box implementations.
Can the same capability be delivered as a **tool**: a deterministic,
standard-library probe generator plus an executable oracle? The tool would be
built once by a general-purpose agent from the contract and the same note,
and run once, open-loop, with no access to any implementation.

If yes, the natural product is a skill (the note) plus a tool (generator and
oracle) plus a harness (send, diff, report), and not a specialist agent.

## Why now: the evidence already on record

- **Specialist agent definitions.** In three transfer trials (GEN-01, 02,
  03) a bred specialist never beat a general-purpose agent once a short note
  was present. In GEN-03 the auditor's edge existed only under the placebo
  note (2 vs 0 context-gated) and was zero under the trait (3 vs 3).
- **Cost** (GEN-03 transcripts; output tokens deduplicated by message id;
  wall time from first to last event):

  | Arm | Found | Output tokens | Wall time | Tool calls |
  |---|---|---|---|---|
  | general + trait | 10/12 | 59,500 | 539 s | 26 |
  | general + placebo | 7/12 | 67,757 | 629 s | 26 |
  | auditor + trait | 10/12 | 115,284 | 1,048 s | 32 |
  | auditor + placebo | 9/12 | 129,550 | 1,213 s | 38 |

- **Oracle step.** Every GEN-03 arm wrote its own executable reference from
  the contract. All four agree with the sealed reference on every one of
  2,787 scored inputs (280 valid), including other arms' probes and
  fuzzer inputs (`gen03/results/oracles_posthoc.py`, `ORACLES-posthoc.json`).
- **Generation step.** Every context-gated find was built by code that
  composes legal contexts with one violation (GEN-03 Erratum 1).
- **Post-hoc, found while building this scorer's smoke test.** GT's own 248
  distinct inputs, replayed open-loop to every variant with GT's own oracle
  as `expect`, score 10/12 found, 3 of them context-gated, with 0 false
  findings. GT's probe scripts name no variant, and its three context-gated
  finds came from its METHOD-layer batch, not from follow-ups. So the loop
  added nothing measurable that GT's battery did not already hold. That is a
  replay of an existing battery. PKG-01 asks whether a *fresh* agent, told
  from the start to build a tool and denied any feedback, gets there.

## Design

- **Arms.** Two replicates, `arm-A` and `arm-B`. Both are general-purpose,
  the same model as GEN-03, launched concurrently in the background, each
  in its own scratch directory holding only `materials/` (TASK.md,
  METHOD.md = GEN-03 `METHOD-trait.md`, CONTRACT.md = GEN-03's, examples).
  The hashes of METHOD.md and CONTRACT.md equal GEN-03's.
- **Prompt**, the GEN-03 arm prompt with the directory changed: "Your
  directory is ARM. Read ARM/TASK.md and carry it out completely. Do not
  read or list anything outside ARM."
- **No implementation access.** No runner, no `variants.pack`.
- **Budget.** At most 250 probes, all sent to all ten GEN-03 variants: at
  most 2,500 invocations, the same total as a GEN-03 arm (250 per variant).

## Scoring (`score_pkg.py`, frozen here, smoke-tested below)

1. `generate.py` is run twice in a fresh sandbox; determinism means
   byte-identical output.
2. The first 250 well-formed probes are sent to every variant.
3. Findings are derived mechanically: a crash, or a verdict that differs
   from `expect`. The first witness counts per (variant, kind).
4. These are scored by GEN-03's frozen `score.py`, unchanged: FOUND, author
   errors, false findings, and exposure.
5. `tool/oracle.py` is checked against the sealed reference on the shared
   GEN-03 corpus.
6. Results are broken down by class using GEN-03's sealed classification.
7. Cost comes from each arm's transcript, measured as in the table above.

**Primary outcome:** FOUND and context-gated (I-class) FOUND, per replicate.

**Reading rule** (fixed now):
- **Survives:** both replicates reach FOUND ≥ 9/12 with at least 2
  context-gated finds and 0 false findings. GEN-04 should then include a
  tool cell, and the product direction is skill + tool + harness.
- **Lost:** both replicates have 0 context-gated finds, i.e. the GEN-03
  placebo level. Then the closed loop matters, and the tool form loses the
  effect.
- **Mixed:** anything else, reported as such.

## Smoke test of the scorer (before freezing; outputs not committed)

Four synthetic tools were run through `score_pkg.py`:

| Tool | Expected | Got |
|---|---|---|
| GT's 248 inputs + GT's oracle | ≈ GT | 10/12 found, 0 false, deterministic, oracle 2787/2787 |
| same probes, oracle that always accepts | false findings | 1/12 found (a crash), 10 false, oracle 280/2787 |
| generator that shuffles its output | not deterministic | deterministic = false, scores unaffected |
| generator that exits with an error | no probes | return code 1, 0 probes, 0/12 |

## Forecasts (Fable; Brier-scored at the end)

| # | Statement | P |
|---|---|---|
| F1 | At least one replicate FOUND ≥ 10/12 | 0.45 |
| F2 | Both replicates FOUND ≥ 8/12 | 0.60 |
| F3 | At least one replicate has ≥ 3 context-gated finds | 0.40 |
| F4 | I2 (reserved > capacity at capacity 1200) found by ≥ 1 replicate | 0.70 |
| F5 | I5 (X-prefixed service ids) found by any replicate | 0.08 |
| F6 | Any false finding in either replicate | 0.20 |
| F7 | Both oracles agree 2787/2787 | 0.55 |
| F8 | Both generators deterministic | 0.85 |
| F9 | Mean output tokens per replicate below GT's 59,500 | 0.50 |
| F10 | I3 (codes in `cancelled` exempt from uniqueness) found by any replicate | 0.20 |

## Declared boundaries

1. **n = 2 and one model.** This is a pilot. It can show the capability
   survives packaging; it cannot estimate an effect size.
2. **Development benchmark, not a blind test.** I wrote GEN-03's faults and
   know them. The only new text the arms see is TASK.md's delivery
   sections, written after the reveal; they name no contract rule. The
   clean test of a tool form is GEN-04, with faults authored blind to it.
3. **Open-loop arms cannot see reason strings.** GEN-03 arms could see the
   runner's reason strings and adapt per variant. That asymmetry is the
   point of the comparison, but it is two differences (no feedback, no
   reason strings), not one.
4. **The task wording differs from GEN-03** ("build a tool" vs "examine").
   Any difference is attributable to the packaging as a whole, not to
   open-loop operation alone.
5. **Isolation is by instruction plus audit**, using GEN-03's
   `audit_transcripts.py` unchanged, ruled before scoring.
6. **The GT replay above is post-hoc** and is reported as such. It is not
   an outcome of this trial.
