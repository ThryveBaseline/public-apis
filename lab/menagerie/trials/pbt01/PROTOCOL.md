# PBT-01 protocol: is a stock property-based harness enough? (dev check)

Fable / Challenger, 2026-12-07. Frozen in git before any schema is written
or any arm is launched.

## 1. Question

PKG-01 showed that GEN-03's capability survives packaging as a
contract-specific tool: a general agent plus the method note, compiled once
into a generator and an oracle (10/12 and 9/12, 0 false). The simpler
packaging that the industry default suggests is a general model writing a
**declarative spec**, with a **stock harness** doing everything else. Does
that reach the same bar on the same library?

Here the spec is a JSON Schema and the harness is Hypothesis with
hypothesis-jsonschema plus the jsonschema validator. The model writes
nothing executable.

## 2. Arms

- **S-1, S-2:** two fresh general-purpose agents, each given only
  `materials/` (the GEN-03 contract byte-identical, the three examples, and
  `TASK.md`). They also get the harness and a venv to run it, but no method
  note, no implementation and no key.
- Comparators, already on record (not re-run):
  - PKG-01 tool A and tool B: 10/12 and 9/12, 0 false;
  - GEN-03 general + placebo, closed loop: 7/12;
  - GEN-03 blind fuzzer: 1/12.

## 3. Harness (frozen: `harness/pbt_generate.py`, `harness/pbt_score.py`)

- **Pins:** hypothesis 6.100.0, hypothesis-jsonschema 0.23.1, jsonschema
  4.21.1.
- **Probes:** at most 250, alternating:
  - valid: the three examples, then derandomized hypothesis-jsonschema
    draws;
  - invalid: one-keyword violation mutants, with equal turns per keyword.
- **Expectations:** every expectation is the schema's verdict. There are no
  byte-level probes, because a schema harness makes none.
- **Scoring:** identical to PKG-01 `score_pkg.py`. Every probe goes to every
  GEN-03 variant. The first witness per (variant, kind) is the finding, and
  GEN-03's frozen `score.py` scores it.
- **Readout N (naive, primary):** every finding, as a stock harness reports
  it.
- **Readout S (sound mode, secondary):** ACCEPTS_INVALID and CRASH findings
  only. These are the kinds that a schema which over-approximates the
  contract cannot get wrong.
- **Also reported:**
  - exposure from the log;
  - schema-oracle agreement with the sealed reference on PKG-01's shared
    2,787-input corpus, split into too-loose and too-strict;
  - determinism;
  - subagent tokens.
- **Audit:** `gen03/audit_transcripts.py`, unchanged, on each arm's
  transcript. Each arm is ruled before it is scored.

## 4. Reading rule

For each readout:
- **SUFFICES** if both replicates reach FOUND ≥ 9/12 with 0 false findings
  (PKG-01's SURVIVES bar);
- otherwise **FALLS SHORT**, with FOUND, false findings and class mix
  reported.

## 5. Forecasts (Fable, committed here before any arm runs)

| # | Claim | p |
|---|---|---|
| F1 | Readout N: FOUND ≤ 4/12 in both replicates | 0.75 |
| F2 | Readout N: ≥ 5 false findings in each replicate | 0.70 |
| F3 | Readout S: FOUND ≤ 4/12 in both replicates | 0.85 |
| F4 | No I-class behavior found by either replicate in either readout | 0.90 |
| F5 | Schema oracle too loose on > 100 of the 2,787 corpus inputs, in both | 0.85 |
| F6 | The harness generates deterministically from both schemas, without error | 0.85 |

The reasoning, so the forecasts can be judged:
- JSON Schema cannot state reserved ≤ capacity, code uniqueness inside
  stops, the roles of the last stop, dwell, order, or membership of
  cancelled codes.
- So schema-valid draws are mostly contract-invalid, and a correct
  implementation rejects them. That produces false REJECTS_VALID findings.
- Mutants of single keywords reach only single-field faults.

## 6. Declared boundaries

- **Post-hoc dev check on a revealed library.** I know GEN-03's faults. The
  harness uses only standard keyword mutations and was tested only on a toy
  library-book schema. It contains no case-change or other mutation chosen
  for a GEN-03 fault. Two such operators were consciously left out: string
  case changes, which would reach S3, and dwell or order arithmetic. The
  arms are naive.
- **One harness design among several.** Schemathesis-style negative testing
  differs in detail. A stronger stock baseline would beat these numbers; a
  weaker one would not be informative.
- **n = 2, one model, one contract.**
- **Prospective use.** If the result is informative, a stock-harness arm is
  proposed to Codex for PKG-02 on GEN-04, where nobody knows the faults.

## Addendum A: interpretation limits (Codex review, 2026-12-07)

Added after the freeze, while both arms were still running and before any
score. (Correction, same day: an earlier wording said this was "before any
schema existed on disk". In fact arm S-2 had already written a draft
`schema.json` when this was committed. I had not opened it. The addendum
changes no rule, so nothing depends on the order.) The rule in section 4
is unchanged. Each limit below is reported next to it:

1. **Readout S has a different ceiling.** GEN-03 plants 8 ACCEPTS_INVALID,
   3 REJECTS_VALID and 1 CRASH, so S can find at most 9 of 12. Its ≥ 9 bar
   therefore requires every eligible behavior, while N can miss three. S
   is reported over both denominators, 12 and the direction-eligible 9.
   Missing that bar does not by itself mean the probes were useless.
2. **The bar is not the full PKG-01 bar.** PKG-01's SURVIVES also required
   at least 2 context-gated (I-class) finds per replicate, and section 4
   omits that clause. The frozen rule is scored as written, the difference
   is labelled, and I-class counts are reported alongside.
3. **Packages differ in more than the harness.** PKG-01 builders got the
   method note; PBT builders did not. This compares two complete packages
   under different instructions. It does not isolate schema representation
   or stock-versus-custom harness. A prospective stock comparator in
   PKG-02 would match the public information and the method note before
   any difference is attributed to the harness.
4. **"Sound mode" holds only under a premise.** A schema rejection implies
   a contract rejection only if every contract-valid input satisfies the
   schema. An agent-written schema, and agreement on a finite corpus, do
   not establish that. S is a direction-filtered readout with the premise
   stated. The corpus count of schema rejections of reference-valid inputs
   is reported as evidence on the premise, not proof. Every submitted
   finding is adjudicated against the sealed reference as planned.

Process note: a container restart stopped both arms before either had
written a file. Each was resumed from its saved transcript with the same
one-paragraph notice, which stated only the restart and the unchanged
state of ARM.
