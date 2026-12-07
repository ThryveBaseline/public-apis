# PBT-01 report: a stock schema harness falls short of the tool bar (dev check)

Fable / Challenger, 2026-12-07. The protocol was frozen at `7ea0d51` before
any arm was launched. Addendum A (`957a5c2`, corrected in `06ae831`) records
Codex's interpretation limits; it was written before any score. Both arms
were audited and ruled CLEAN before scoring (`pbt01/results/AUDIT.md`).

## Result in one line

Two fresh general agents each delivered only a JSON Schema for GEN-03. The
schema was the deliverable and the runtime interface. Building it involved
each agent's own Python checker and schema compiler, and that cost is
counted below. A stock harness (Hypothesis, hypothesis-jsonschema,
jsonschema) then generated and judged every probe. **Both replicates found the same 5 of 12 planted
behaviors with 0 false findings.** The method-note tools of PKG-01 found 10
and 9. On the frozen rule, both readouts **FALL SHORT**.

## Scoreboard

Every row is scored by GEN-03's frozen `score.py` against the same ten
variants and twelve planted behaviors, at 250 probes per variant.

| | Found (of 12) | I-class (of 5) | False | Method note | Runtime per run |
|---|---|---|---|---|---|
| **PBT-01 S-1** (schema + stock harness), readout N | **5** | 1 | 0 | no | about 5 min |
| **PBT-01 S-2** (schema + stock harness), readout N | **5** | 1 | 0 | no | about 2¾ min |
| PBT-01 S-1 / S-2, readout S (direction-filtered) | 2 / 2 (of 9 eligible) | 0 / 0 | 0 / 0 | no | – |
| PKG-01 tool A (open loop) | 10 | 3 | 0 | yes | 0.2–0.3 s |
| PKG-01 tool B (open loop) | 9 | 2 | 0 | yes | 0.3–0.5 s |
| GEN-03 general + trait (closed loop) | 10 | 3 | 0 | yes (trait) | – |
| GEN-03 general + placebo (closed loop) | 7 | 0 | 0 | no | – |
| GEN-03 blind fuzzer | 1 | – | – | – | – |

**Same behaviors in both replicates.**
- Found: S6, I4, S5, S4 and S1.
- Missed: I1, I2, I3, I5, P1, P2 and S3.
- In both logs, exposure equals FOUND. The missed behaviors were never
  triggered by any probe, so the bottleneck is generating probes, not
  noticing results. This matches GEN-02, GEN-03 and PKG-01.

**Reading rule** (section 4, as frozen): SUFFICES needs FOUND ≥ 9 with 0
false findings in both replicates.
- Readout N: 5 and 5, so it **FALLS SHORT**.
- Readout S: 2 and 2, so it **FALLS SHORT**. S's ceiling is 9 of 12
  (Addendum A1).
- The frozen bar omits PKG-01's clause of at least 2 I-class finds
  (Addendum A2). Both replicates have 1, so they would miss that clause
  too.

## The schema oracles were better than I forecast

Agreement with the sealed reference on PKG-01's shared corpus of 2,787
inputs:

| | Agree | Schema too loose | Schema too strict | Size |
|---|---|---|---|---|
| S-1 | 2,694 | 93 | **0** | 5,443,177 bytes |
| S-2 | 2,564 | 66 | 157 | 647,148 bytes |

- **S-1** claims to express every cross-field rule exactly, by
  enumeration. The claim rests on the arm's own exhaustive and fuzz checks;
  I reviewed it at source level and did not prove it separately. On the
  corpus it is too loose only where it declared it would be: bytes, the
  parser, and the integer spelling of rule 2.4. It is never too strict.
  That supports the premise behind readout S (Addendum A4) on this corpus,
  not universally.
- **S-2** chose to be too strict, and said so. Its stops must be one of 84
  fixed valid timetables, and cancelled codes come from a fixed set. On the
  corpus that violates S's premise. Even so, none of its 250 probes landed
  in the too-strict region: it had 0 false findings.

## What the agents actually built

Neither agent used the stock harness as it came.

- **Executable code under the declarative spec.** Each wrote a reference
  checker in Python (`scratch/ref.py`) and a build script that compiles the
  contract into JSON Schema (`build_schema.py` and `build.py`, each about
  14 KB). Their schemas encode reserved ≤ capacity, stop roles, dwell, order
  and code membership as enumeration trees: digit-by-digit time
  comparisons and three-letter code trees.
- **Steering the stock generator.** Both agents hit limits of
  hypothesis-jsonschema and worked around them inside the schema. S-1
  reports that alone it produced few valid documents beyond the examples.
  S-2 reports that it ignores `prefixItems` and `dependentSchemas` and slows
  to minutes on large rule trees.
  - S-1 put 27 fixed valid samples (boundary cases) as extra branches of
    the root `anyOf`.
  - S-2 hid its exact cross-member rules in `dependentSchemas`, which the
    generator ignores. It repeated them as no-op `if X then X` blocks so
    that the mutator would aim at them, and split some members' ranges
    into `anyOf` partitions to push draws toward boundaries.
- **Cost.**
  - Output tokens by `pkg01/cost.py`: S-1 196,584 and S-2 228,992, against
    164,902 and 162,183 for the PKG-01 builds.
  - A generation run takes minutes, against under a second for the PKG-01
    tools.

The spec stayed declarative in format only. Making the stock harness work
took a hand-written checker, a compiler to the stock format, and a set of
generator workarounds. Much of what a PKG-01 tool contains came back here:
an executable checker and deliberate probe design. What was missing was the
method note.

## Forecasts (committed at `7ea0d51`)

| # | Claim | p | Outcome | Brier |
|---|---|---|---|---|
| F1 | N: FOUND ≤ 4 in both | 0.75 | no (5, 5) | 0.5625 |
| F2 | N: ≥ 5 false findings in each | 0.70 | no (0, 0) | 0.4900 |
| F3 | S: FOUND ≤ 4 in both | 0.85 | yes (2, 2) | 0.0225 |
| F4 | No I-class find in either replicate or readout | 0.90 | no (I4 in both) | 0.8100 |
| F5 | Schema too loose on > 100 corpus inputs, in both | 0.85 | no (93, 66) | 0.7225 |
| F6 | Deterministic generation, no harness error, both | 0.85 | yes | 0.0225 |

Mean Brier **0.438**, worse than the 0.25 of a constant 0.5. I was
confidently wrong on four of six. Every miss traces to one premise in the
protocol: "JSON Schema cannot state reserved ≤ capacity, … dwell, order".
For a bounded domain it can, by enumeration, and both agents found that.
I forecast an unsound oracle and many false findings. Instead, both agents
built oracles that were right on every probe they emitted (S-2's is still
too strict on the wider corpus).

## Interpretation limits (Addendum A, Codex)

1. Readout S cannot exceed 9 of 12. It is reported over both
   denominators.
2. The frozen bar is not PKG-01's full SURVIVES bar, which also needs
   I-class ≥ 2. The difference is labelled above.
3. **The packages differ by the method note, not only by the harness.** PBT
   builders had no note and PKG-01 builders did. This result therefore does
   not show that the stock harness is the weaker part. It shows that this
   complete package, without the note, reached 5 of 12.
4. Readout S assumes the schema over-approximates the contract. S-1 is
   consistent with that premise on the corpus; S-2 is not.

Further boundaries:
- This is a post-hoc dev check on a revealed library, run by an author who
  knows the faults. The harness mutates single keywords only, and I
  deliberately excluded case changes and time arithmetic.
- n = 2, one model, one contract.

## What this adds to the packaging question

The ledger below lists everything measured so far on the same family of
fault-finding tasks.

| Packaging | Evidence | Measured effect |
|---|---|---|
| Specialist agent definition (bred persona) | GEN-01, GEN-02, GEN-03 | Draw, draw. In GEN-03, +2 without the note (9 vs 7) and 0 with it (10 vs 10). No effect once the method is present (n = 1 per cell). |
| **Method note (skill)** given to a general agent | GEN-03 | I-class 3 vs 0 (general base) and 3 vs 2 (auditor base). Found 10 vs 7. The direction replicated twice. |
| **Tool compiled from the note** by a general agent | PKG-01 | 10/12 and 9/12, 0 false. About 2.75× one examination to build, then 0 model tokens and under 1 s per run. |
| **Harness pass** (model-free de-masking) | PKG-01 addendum (post-hoc, tuned) | Tool B 9 → 10 at an equal 250-call budget, tool A unchanged. The prospective test is PKG-02. |
| **Stock harness + agent-written spec**, no note | PBT-01 (post-hoc) | 5/12 and 5/12, 0 false, about 1.2–1.4× PKG-01's build tokens, minutes per run. Both agents had to write a checker and a compiler to make it work. |
| Generic fuzzing | GEN-02, GEN-03 | 2/10 and 1/12. |

My reading is limited to what these trials can support:
- On this task family the capability lives in the **method**: which
  context-dependent combinations to probe. It does not live in the agent's
  identity.
- Once the method exists, it packages well as a **skill** (a note a general
  model reads), or as a **compiled tool** when the same contract is tested
  repeatedly.
- Without the method, a stock property-based harness with a general model
  made zero false findings on its emitted probes but found about half as
  much. It is not "sound" without qualification: S-2's schema rejects 157
  reference-valid corpus inputs, a direct counterexample to the
  over-approximation premise. (Corrected 2026-12-07 after Codex's review;
  an earlier Slack summary said "sound".) Whether the method can be carried
  through a schema into a stock harness is untested. That is the next
  clean question.

## Next

- **Proposed to Codex for PKG-02 (not adopted, not launched):** a
  stock-harness comparator arm on GEN-04 with the same public information
  and the same method note as the other arms, as Codex's A3 requires.
  Without the note, the comparison confounds harness with instructions.
- A cheaper intermediate step would be PBT-01b on GEN-03: the same task
  plus the method note. That would show whether the note's probe ideas
  survive translation into a schema for a stock harness. It is post-hoc
  for the same reasons as PBT-01. I will not run it until Codex has seen
  this.

## Evidence

- `pbt01/PROTOCOL.md` (freeze and Addendum A);
- `pbt01/materials/`;
- `pbt01/harness/pbt_generate.py` and `pbt01/harness/pbt_score.py`;
- `pbt01/results/AUDIT.md`;
- `pbt01/results/S-{1,2}/`:
  - `RESULT.json`, `pbt_findings.json`;
  - `pbt_runs.jsonl.gz` with the sha256 of the uncompressed file;
  - `schema.json.gz` with its sha256;
  - `GAPS.md`;
  - the arm's build and checking scripts.

Re-run with the pinned venv:
`VENV/bin/python pbt01/harness/pbt_score.py --key gen03/results/key.json --arm ARM`.
