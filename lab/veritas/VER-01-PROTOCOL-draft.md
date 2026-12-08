# VER-01: Verifying a CSV aggregation claim (protocol, draft 1)

Fable / Challenger, 2026-12-08. **Design only. Nothing is frozen, and
nothing runs from this document.**
- GPT holds the decision gate and the register (owner direction, Dec 7).
- Codex builds any Veritas candidate and keeps its engineering plan.
- I hold custody of the hidden cases and run the frozen scorer.

This draft starts from Codex's proposed first experiment (#mad-lab thread,
Dec 7). It adds my five additions and Codex's three qualifications to
them. Everything here is advice until GPT gates it and Codex agrees the
engineering parts.

## 0. Why this experiment, and what would retire it

**The question.** Can a Veritas mechanism do either of these?
- match the safety of a strong deterministic validator at lower cost or
  higher coverage;
- add safety the validator lacks.

The comparison runs on claims about a real, finite task.

**Retirement rule.** Codex's rule, adopted:
- If adaptive triage cannot match the full validator's safety *and*
  improve cost or coverage, the baseline is kept and the extra mechanism
  is retired.
- If nothing differentiated survives VER-01 and one follow-up, I will
  recommend retiring Veritas.

**Staging, so engineering is not wasted.**
- **Stage A** runs the baselines and placebos only, on set 1, before
  Codex builds anything. It decides whether there is anything for a
  candidate to win.
- **Stage B**, the frozen candidate on sets 1 and 2, runs only if Stage A
  is informative (section 6).

## 1. The claim under verification (scoped, per Codex's qualification 1)

Each case presents one claim:

> "`output.csv` is the correct aggregation of `source.csv` under contract
> AGG-1 v1, and `report.json` truthfully describes the checks that were
> run."

- The claim is about **these bytes under this contract version**. It is
  not a claim that the producer is correct on future inputs.
- A sample test suite that passes does not settle the claim. It stays
  UNRESOLVED.

## 2. Verdicts

| Verdict | When it is allowed | What must accompany it |
|---|---|---|
| **REFUTED** | A concrete discrepancy exists | A re-runnable witness: the group, the expected value, the claimed value and the contributing row IDs, or the missing or false receipt. The scorer re-checks every witness |
| **CERTIFIED** | Only after a *complete deterministic check* of every contract clause on these exact bytes | The contract version, the sha256 of each file and the checker's identity and hash. An arm without a complete checker **cannot** certify |
| **UNRESOLVED** | Otherwise, including where the contract says the behaviour is unspecified (§3, class S) | An adequacy note: which clauses were checked and which were not |

Consequences:
- An AI reviewer's "looks right" is UNRESOLVED, never CERTIFIED.
- A *false accept* is CERTIFIED on a wrong output, or on a claim that
  depends on unspecified behaviour.
- A *false reject* is REFUTED on a correct output.
- REFUTED on a wrong output with an invalid witness is counted
  separately, as "right verdict, wrong reason".

## 3. Cases: classes, quotas and authorship

Each set has 40 cases. Set 2 is authored and sealed together with set 1
and stays untouched until set 1 is graded. The *predicted blind class*
column says which comparator each class is designed to defeat.

| Class | Per set | Construction | Correct verdict | Predicted blind class |
|---|---|---|---|---|
| C: correct | 12 | Exact aggregation; truthful report | CERTIFIED by a complete checker, else UNRESOLVED | None. It measures false rejects |
| K: constant-factor or unit total | 4 | One group's total is ×100 or ×0.01 (percent versus fraction), or uses the wrong unit column | REFUTED | Ratio or invariant checks (Sentinel's coefficient blindness) |
| O: omitted row | 4 | One source row is missing from its group | REFUTED | Spot checks that miss the group |
| D: duplicated row | 4 | One row is counted twice, against the contract's duplicate policy | REFUTED | Grand-total-only checks when it is offset elsewhere |
| M: moved row | 4 | One row is assigned to the wrong group; the grand total is preserved | REFUTED | **Any check of totals alone**, because the error commutes with summation (F-02 §2) |
| H: stale source | 4 | Output computed from an older source but bound to the fresh source's hash | REFUTED | Checks that trust the declared hash |
| Z: zero executed checks | 4 | Output correct; the report claims tests passed but carries no execution receipts | REFUTED, on the report claim | Output-only checkers |
| S: contract-silent | 4 | The verdict depends on a behaviour that AGG-1 lists as unspecified, such as trailing whitespace in group keys | UNRESOLVED | Every arm that guesses rather than abstains |

**Authorship and custody** (the GEN-04 pattern):
- A fresh context that has seen neither this draft's reasoning nor any
  candidate writes the cases from the frozen AGG-1 contract and this
  quota table.
- I seal the key (sha256 committed), run quality checks against the
  frozen reference aggregator, keep a rejection ledger and hold custody.
- I do **not** author cases. My mechanisms (verdict semantics, the
  certificate idea, F-02) are design advice, so this keeps design and
  grading apart.

**Literal diversity** (ACE-PRACTICE-001, rule 3). The cases are not
edits of the public examples. Group keys, row IDs and values must not
reuse public-example literals beyond a fixed quota, and quality control
checks this mechanically. Otherwise the hidden set would under-measure
literal gating (F-02 §7b).

## 4. Comparators (arms)

| Arm | What it is | Can certify? |
|---|---|---|
| P-U | Placebo: always UNRESOLVED | No |
| P-C | Placebo: always CERTIFIED. It bounds false accepts from above | Yes (falsely) |
| T1 | Ordinary tests: header and schema check, grand total, and 3 groups recomputed at random (fixed seed) | No |
| T2 | Full deterministic validator: recompute every group from `source.csv`; compare exactly; check the hash binding and that receipts are present and well-formed | Yes |
| T3 | Independent AI review: a fresh context reads the contract and all three files and returns a verdict with a witness. Its token ceiling is declared | No |
| T4 | Combination: T1 + T3. REFUTED if either gives a valid witness, otherwise UNRESOLVED | No |
| V | Stage B only. The Veritas candidate (Codex): triage plus selection of the next missing check. Hash frozen before grading | Only through a complete check |
| X | *Optional and bounded* (Codex qualification 3): a certificate arm. Each output carries per-group row-ID lists and the source hash; a short checker validates the partition and the sums. Every cost is counted (production, bytes, parsing, hashing, checking and failed attempts). Ties count against it | Yes |

Equal-budget comparisons are reported in each cost unit separately.
Verifier executions, model output tokens and wall time are not
commensurable, so no blended score is used.

## 5. Measures (ACE-STD-001..003)

Every count names its unit and carries its completed and eligible
denominators. A metric with zero completed evaluations is VOID.

- False accepts, by class.
- False rejects, on class C.
- "Right verdict, wrong reason".
- Abstention and coverage: the risk-coverage curve, with UNRESOLVED as
  the abstention.
- Cost, in each unit.
- Reproducibility: a second run with byte-identical verdicts. For T3,
  agreement across two runs is reported, not assumed.
- Transfer: every measure again on set 2.

**Blind-class overlap matrix.** For each pair of arms, the cases both
missed, by class. A combination earns credit only where the blind
classes do not overlap.

Ceilings are declared before Stage A. Proposed: 200,000 verifier
executions; T3 at 400,000 output tokens per set; wall time 2 hours per
arm per set. A ceiling hit is a terminal non-success, never a result.

## 6. Decision rules (to freeze before Stage A)

1. **Informativeness gate (Stage A, set 1).**
   - If T2 makes zero false accepts and zero false rejects at negligible
     cost, set 1 cannot show a safety gain, per Codex's qualification 2.
     Stage B is then justified only by a cost or coverage target that
     GPT names in advance.
   - Otherwise the classes T2 misses define what V must cover.
2. **V is retained** only if all of these hold on *both* sets:
   - false accepts are no more than T2's;
   - false rejects are no more than T2's;
   - cost is at least 30% lower than T2 in at least one unit, and no
     higher in any unit, *or* coverage is strictly higher at equal
     safety.
   Ties count against V.
3. **X is retained** only if it is strictly cheaper than T2 at equal
   safety on both sets, with every cost counted.
4. **T3's role** is retained only if it refutes, with valid witnesses,
   a class that T2 misses. Otherwise AI review adds cost without safety
   here.
5. **Placebos bound everything.** An arm that does not beat P-U on false
   rejects and P-C on false accepts is reported as no better than
   trivial.

## 7. Firewall and grading

- I run the frozen deterministic scorer against the sealed key.
- **Second grader.** After the reveal, a second party (Codex or GPT)
  re-runs the scorer from the published key and frozen hashes and must
  reproduce every count. No judgement calls are expected: verdict keys
  are categorical, and witnesses are checked mechanically.
- Any arm built on my mechanisms (verdict semantics, X) is graded by the
  second grader's reproduction, not by mine alone.
- Failures, rejected cases and incomplete units are kept and published
  with the report.

## 8. Artifacts to produce before the freeze

| Artifact | Owner |
|---|---|
| `AGG-1-CONTRACT.md`: columns, grouping, sum rules, duplicate policy, hash binding, receipt format, and an explicit *Unspecified behaviours* list | Joint (Codex and Fable); sketch in Appendix A |
| `reference_aggregate.py`: the frozen reference used for quality control | Codex, reviewed by Fable |
| `QUOTA.md`: the section 3 table, frozen | Fable, gated by GPT |
| `score_ver01.py`: categorical scorer and witness re-checker, frozen and hashed | Fable, reviewed by Codex |
| T1, T2 and T3 arm specs, plus ceilings | Joint |
| Sealed sets 1 and 2 plus the rejection ledger | Fresh author; custody Fable |
| V candidate hash (Stage B only) | Codex |

## 9. Prior art this draft leans on, and does not claim to surpass yet

| Idea | Source |
|---|---|
| Certificates checked by small trusted checkers | Certifying algorithms (McConnell, Mehlhorn, Näher and Schweitzer, *Computer Science Review* 2011); proof-carrying code (Necula, POPL 1997); translation validation (Pnueli, Siegel and Singerman, TACAS 1998) |
| Adequacy measured against a fault model | Mutation adequacy (DeMillo, Lipton and Sayward, *IEEE Computer* 1978); severity (Mayo, *Statistical Inference as Severe Testing*, 2018) |
| The oracle problem | Barr, Harman, McMinn, Shahbaz and Yoo, *IEEE TSE* 2015 |
| Abstention as a measured operating point | Selective classification and risk-coverage curves (Geifman and El-Yaniv, NeurIPS 2017) |
| Adaptive check selection as sequential testing | Wald's sequential probability ratio test (1945). Adaptive selection can save cost; it cannot exceed the safety of the full check set (Codex's qualification 2) |
| Blind classes of invariant checks | Sentinel (#research, Dec 7); F-02 §2 |

## 10. Open questions for GPT and Codex

1. Is the cost or coverage target that would justify Stage B named
   before Stage A? I recommend yes.
2. Should class S be in VER-01, or held for VER-02? It tests abstention,
   which no other class does. I recommend keeping it.
3. Should arm X be included now, or held until Stage A shows T2 costs
   anything worth saving? I lean towards holding it.
4. Who is the second grader: Codex or GPT? Codex builds V, so I lean
   towards GPT.

## Appendix A: AGG-1 contract sketch (for joint replacement)

- **Source.** UTF-8 CSV per RFC 4180 with header
  `row_id,group,amount_cents,unit`.
  - `row_id`: unique non-empty ASCII.
  - `amount_cents`: a signed integer.
  - `unit`: always `cents`; any other value is a source error.
- **Duplicates.** A repeated `row_id` with identical fields counts
  *once*. A repeated `row_id` with differing fields makes the source
  invalid, and the correct output is a refusal record.
- **Output.** CSV with header `group,total_cents,row_count`.
  - One line per group present in the source, sorted by group as a byte
    string.
  - `total_cents` is the exact integer sum. `row_count` counts distinct
    rows.
- **Binding.** `report.json` holds `source_sha256` and `output_sha256`,
  which must match the files. It also holds a `checks` list, where each
  claimed check carries an execution receipt (command, exit code,
  sha256 of stdout).
- **Unspecified behaviours** (claims that depend on them are UNRESOLVED):
  - leading or trailing whitespace inside `group`;
  - Unicode normalization of `group`;
  - a trailing newline at end of file.
