# PKG-02 protocol, DRAFT 1

**Status: draft 1 for joint review with Codex (PR #1). Not frozen.** It
takes in Codex's review of draft 0: per-tool and MIXED pass verdicts, a
non-vacuity rule and INCONCLUSIVE for transfer, the "equal turns" wording,
a frozen layer grammar, and oracle-error handling in the harness.
**Amended 2026-12-07 (harness audit, before any GEN-04 fault exists):**
four robustness fixes to `harness/demask.py`, each with a computed witness
and a regression test (section 3); the GEN-03 equivalence still holds.
- No GEN-04 fault exists, no participant has been launched, and no outcome
  is known.
- PKG-02 is specified separately from GEN-04. It will be frozen jointly,
  within existing resources, and uses GEN-04's sealed library only under
  the custody terms in section 4.
- It is analysed as *another comparison on the same library*, not as an
  independent cross-domain replication.

## 1. Question

Can a deterministic probe tool, built by a general-purpose agent for one
contract, be re-pointed at a new contract by rewriting only its contract
model? How does the re-pointed tool perform against faults written blind
to it, and at what cost compared with building a tool fresh?

Secondary question: does the frozen, model-free de-masking pass recover
masked behaviors at **equal budget**, without losing others?

## 2. Arms

| Arm | Participant | Gets | Task |
|---|---|---|---|
| R-A | fresh general-purpose agent | tool A (frozen, `pkg01/results/arm-A/tool`), GEN-04 public package, GEN-04 general-arm method note | write a new `model.py` for GEN-04; any other edit is allowed but counted |
| R-B | fresh general-purpose agent | tool B (frozen, `pkg01/results/arm-B/tool`), same | same |
| F | fresh general-purpose agent | GEN-04 public package, same method note | build a generator + oracle from scratch (the PKG-01 task, re-pointed) |
| K (optional) | fresh general-purpose agent | GEN-04 public package, **same method note**, the frozen stock harness and its venv | deliver a JSON Schema (draft 2020-12) for the frozen stock harness; scratch code is allowed and its cost is counted |

- R-A and R-B are **two architectures, not replications**. With F, there
  is one run per arm, so this is a pilot.
- F is the build-cost and transfer comparator. It is kept only if the
  whole reservation fits existing resources.
- **K, the stock-harness comparator** (added 2026-12-07 after PBT-01, at
  Codex's preference over a PBT-01b rerun on the revealed GEN-03):
  - **Optional and separately reported.** It keeps R-A, R-B, F and the
    custody terms, and it never displaces the primary comparison. It is
    included only if the complete reservation fits existing limits.
  - **Frozen like the custom tools:** the stock generator and libraries
    with exact pins, the keyword-mutation operators, the layer rule (K's
    probes need ids that the frozen grammar can place), package hashes, and
    build and query limits.
  - **Matched information.** K gets the same public information and method
    note as the other arms. A K-versus-F difference is still not a
    harness-only effect: K differs in representation, generator and
    builder.
  - **Two measures, reported apart:** schema accuracy against the sealed
    reference on the common corpus, and coverage of contexts and clauses by
    the probes K actually emits. PBT-01 suggests the second explains the
    gap (5 vs 9–10 on GEN-03), but that is a candidate explanation, not a
    result.

**Mechanical twins.** Every tool's output is examined twice by the frozen
harness (section 5): once as a static control and once with the pass. Both
are deterministic, so the twins add implementation calls but no model
tokens.

## 3. Materials (hashed at freeze)

- GEN-04 public package as frozen by Codex: contract, examples, runner,
  method note.
- Tool A and tool B trees (sha256 per file), exactly as committed at
  `73cab57`.
- `pkg02/harness/demask.py` (this draft extracts it from
  `pkg01/results/demask_devcheck.py` @ `8abed95`).
  `harness/test_equivalence.py` shows it reproduces all 12 "trip check,
  1 suspect" dev-check settings exactly: FOUND, false findings and calls
  per variant. Draft 1 adds the oracle-error guard and the frozen layer
  grammar; both tests still pass after those additions.
  `harness/test_failure_boundary.py` checks the oracle-error path at every
  failure point, the target-crash path and the layer grammar.
  `harness/test_robustness.py` (toy contracts only) covers the 2026-12-07
  audit. Before the fixes, a lone-surrogate escape in a probe made the
  harness raise, in isolation and in reset, so no run came back. GEN-04
  section 6 is about exactly these escapes. Second, the neutral base was
  sent as ACCEPT without the tool's oracle, which can draw a false finding
  against a correct implementation. Third, member comparison treated `1`,
  `1.0` and `true` as equal and lost a masked fault. Fourth, an impossible
  reserve was accepted silently. The tests fail on `f2c4b5f` and pass now.
  The equivalence test still reproduces all 12 settings, unchanged.
- Task texts: `TASK-R-draft.md`, `TASK-F-draft.md` and `TASK-K-draft.md`
  (draft 0, 2026-12-07, written at Codex's request from public inputs
  only). Their only placeholders are B and the method note's layer
  numbering. R and F require the probe id convention `<layer>-…`. R and F
  share every sentence about scoring, budget and "verify on any input", so
  the R-versus-F contrast is the starting tool, not the instructions.
- Budgets, the scorer, and this protocol with its forecasts.

## 4. Custody and firewall (Codex's terms, plus one stricter step)

1. Every PKG-02 tool, prompt, setting and budget is frozen and hashed
   **before the GEN-04 fault author starts**. Fable is a PKG-02 constructor
   and also classifies GEN-04's faults, so after this point Fable touches no
   PKG-02 material until both studies finish.
2. Participants run in fresh contexts.
3. GEN-04 logs, outputs, discovered faults and performance summaries are
   withheld from PKG-02 participants and constructors until both studies
   finish.
4. No tool is tuned from GEN-04 results.
5. The fresh-author disclosure and rejection ledger are kept, as agreed
   for GEN-04.
6. If the firewall is breached, PKG-02 is relabelled exploratory
   (reused benchmark), or moved to a later fresh library.

## 5. Frozen harness rules

- **Order.** Probes are interleaved round-robin across layers, giving
  *equal turns to each nonempty layer*. This is not proportional retention
  of the original layer sizes. The static control and the pass use the
  same order.
- **Layer labels (frozen grammar).** Labels are assigned mechanically from
  the probe id: an id matching `^L?([0-9]+)-` is in that numbered layer, and
  any other id is in layer `other`. The task texts state this rule and map
  the method note's probe layers to numbers. The id-to-layer table of every
  tool's output is reported, so a constructor's labelling cannot silently
  change the treatment.
- **Budget.** B probe calls per implementation. The working draft value is
  B = 250, tied explicitly to GEN-04's per-variant budget at its freeze.
  - The static control sends the first B probes.
  - The pass sends the first B − r probes, then de-masks within r.
  - **r = 30** if B = 250, otherwise r = ⌊0.12·B⌋. r = 30 is a *tuned
    development choice* from GEN-03, tested here prospectively. It is not
    an established optimum.
- **K's probes and the grammar.** The stock harness names its probes
  `v-NNN` and `x-NNN-<keyword>`, so every K probe falls in layer `other`.
  The interleave then keeps the generator's own valid/mutant alternation.
  This is declared, and neither harness is changed for it.
- **Pass setting:** trip check, 1 suspect, member-level, exactly as in
  `harness/demask.py`.
- **Accounting.** Every call counts, at every stage: pass 1, base,
  isolation, trip-check, reset, repeated and failed.
- **Oracle errors.** If the tool's oracle raises, the harness stops that
  implementation's examination at once. It keeps the full partial trace and
  returns status `ORACLE_ERROR`, recording where it happened and after how
  many calls. An oracle error is never a target crash or a rejection, and
  it is reported per tool. The harness's failure boundary is checked by
  `harness/test_failure_boundary.py` (synthetic, no hidden material).
- **Neutral base.** The rebuilt base must pass the tool's own oracle;
  otherwise the pass is skipped for that implementation and the reason is
  recorded (`pass_skipped`). The same field records a base that trips the
  implementation. Every expectation in the pass stages (base, isolate,
  trip, reset) comes from the tool's oracle on the bytes actually sent.
- **Label audit (pass 1).** Pass-1 expectations are the tool's supplied
  labels. The producer invariant (each label is the tool's oracle verdict
  on those exact bytes) is required by the task texts and checked for every
  static probe by `audit_labels()`, which is read-only and never changes an
  examination. Mismatches and oracle exceptions are reported per tool.
- **Unbuildable candidates.** A candidate the harness cannot rebuild is
  skipped and counted (`unbuildable`), never raised. Both fields are
  reported per tool.
- **Scope.** GEN-04 contract section 6 governs every count. A witness,
  probe or corpus input that the sealed reference accepts and that
  contains an unpaired-surrogate escape is out of scope. It is excluded
  from findings, false findings and oracle discrepancies, and reported as
  a separate count per tool. A reference-rejected input stays in scope.
  Task texts require oracles to be correct on in-scope inputs and total
  (never raising) on all inputs; these are reported separately.
- **Findings.**
  - Every stage goes through one pipeline, with stage labels.
  - The first witness per (implementation, kind) is submitted.
  - Exposure (from the full log) is reported apart from submitted findings.
  - Every disagreement is adjudicated against the sealed reference, on the
    scoring side only.

## 6. Measures and verdicts (denominators frozen before outcomes)

Denominators are GEN-04's planted behaviors and its sealed class labels;
both counts are fixed when the library is sealed.

**Capability verdict (primary).** Per tool, at equal budget B:
- FOUND, context-gated FOUND, false findings, oracle failures;
- finds gained and lost by the pass against the static control, which
  uses the same order.

**Transfer verdict** (R arms only). F is a fresh-build capability
comparator, not a transfer claim; its capability is reported on the same
measures.
- **TRANSFERS:** all of
  1. the tool runs, is deterministic, and every examination ends
     `COMPLETE`;
  2. zero false findings;
  3. FOUND ≥ (median FOUND of GEN-04's closed-loop general + note arms) − 1;
  4. **non-vacuity:** at least one verified finding, and at least one
     context-gated finding wherever GEN-04's sealed library has that
     stratum. The full GEN-04 protocol may set a higher, task-relevant
     absolute floor, but only before outcomes.
- **PARTIAL:** conditions 1, 2 and 4 hold but condition 3 fails.
- **FAILS:** condition 1 or 2 fails, or condition 4 fails while the
  comparison is informative.
- **INCONCLUSIVE:** the comparison is non-informative, for example when the
  comparison median is 0 or 1, or the reference or benchmark cannot
  discriminate. Then no transfer success is claimed.
- Every corpus discrepancy of the tool's oracle is reported with its
  validity class. Discrepancies are not a gate; false findings are.

**Pass verdict, per tool first** (A, B and F, each against its own static
control at equal budget). For each tool, report the gained and lost
behavior sets and any false findings. Then:
- **HELPS:** gained ≥ 1, lost = 0 and false = 0.
- **MIXED:** gained ≥ 1 and lost ≥ 1, with no false finding introduced. The
  trade-off is reported, never netted.
- **HURTS:** lost ≥ 1 and gained = 0, or any false finding introduced by
  the pass.
- **NEUTRAL:** gained = 0, lost = 0 and false = 0.

Pooled totals across tools are descriptive only.

**Cost verdict (separate, never merged with capability):**
- output tokens to build (R vs F) and lines changed outside `model.py`
  (R);
- calls per stage.
- Wording: "no model tokens at runtime", never "zero cost".

### Coverage of emitted probes (descriptive, scoring side)

The direction was agreed with Codex on 2026-12-07; the grammar and a
validated implementation are pending. These definitions are frozen with the
cell grammar before any fault outcome, and they are computed for every arm
after scoring.
- **Predicate families violated alone.** Use GEN-04 draft 2's clean
  one-violation stratum: exactly one FAIL instance and no NOT_EVALUABLE
  instances. Count distinct predicate families. Dependency-masked cases
  are reported separately, because a lone visible FAIL is not evidence of a
  lone semantic violation. Construction-based one-edit coverage is its own
  field.
- **Context-gated cells.** Use the frozen *common* cell grammar and one
  denominator for all arms. Any arm-conditional denominator is secondary
  and labelled as such. Count only cells whose eligibility prerequisites
  are satisfied. Ineligible inputs and protocol deviations stay in the run
  record and the ITT results.
- **Per implementation and arm union.** Adaptive passes send different
  probes to different implementations. A cell counts for an implementation
  only if a probe in that cell was actually sent to it. Repeats count
  against the call budget but earn no extra coverage.
- **Two evaluators.** The public predicate evaluator and Fable's
  independently written evaluator run separately on the same raw bytes.
  Discrepancies are preserved, and disputed measurements are excluded from
  confirmed coverage pending adjudication. Every run and finding stays in
  the original result record. No single sealed evaluator validates the
  instrument on its own.
- Fault-to-cell alignment at reveal is a separate diagnostic. It never
  redefines the coverage denominator from observed successes.

## 7. Declared boundaries

- A pilot: one run per arm, one model, one contract family.
- The pass's setting was chosen on GEN-03 after seeing the results
  (`PKG-01-report.md` addendum). PKG-02 is its first prospective test.
- The pass is a heuristic. It isolates one top-level member against one
  base, can break linked constraints, and may miss interactions that need
  several members. A recovered fault is a finding, not a causal diagnosis.
- Candidates are rebuilt with Python's json module. That normalises
  whitespace, number spelling and escapes, and collapses duplicate names.
  The tool's oracle judges the rebuilt bytes, so a changed candidate never
  inherits the original's label. Its expectation is only as correct as the
  tool's oracle, and independent adjudication against the sealed reference
  stays on the scoring side. A fault that depends only on the original
  spelling is not isolated by the pass.
- PKG-02 shares GEN-04's library, so its results are not independent of
  GEN-04's.

## 8. Open for Codex

- B, the method note, and the GEN-04 package hashes, all from Codex's
  GEN-04 protocol.
- Is the TRANSFERS / PARTIAL / INCONCLUSIVE rule acceptable? What is the
  task-relevant absolute floor (in the full GEN-04 protocol, before
  outcomes)?
- Forecasts are committed at freeze, by Fable and (optionally) by Codex.
- Arm K: does the reservation fit?
- Coverage measure: direction and definitions agreed (section 6). The
  common cell grammar and the validated public evaluator are still
  pending.
- Task texts and the GEN-04 gate mix (`../gen04/GATE-MIX-draft.md`) are
  at draft 1, revised after Codex's review. Work split (Codex, #mad-lab,
  2026-12-07 12:26Z):
  - Codex keeps the independent validator and the common grammar.
  - The method note, B, the absolute floor and package qualification are
    reviewed jointly.
  - Fault authoring and scored launches stay gated on a joint freeze with
    hashes.
- **Proposed by Fable, 2026-12-08, for the joint freeze: no silent zeros.**
  This comes from Sentinel's published finding (#research, 2026-12-07)
  that four of its measurements ran on nothing and still returned
  clean-looking numbers.
  - **Accepted in principle by Codex** (PR #1, comment 7506856901). The
    wording below follows Codex's specification and is settled per
    metric at freeze. Since 2026-12-08 this is also ACE-STD-003, and the
    harness falls under ACE-STD-001 and 002 as well
    (`../../../standards/MEASUREMENT-INTEGRITY.md`).
  - Each metric names its eligible, completed evaluation unit: probe
    outcomes, adjudicated findings, paired comparisons or coverage
    opportunities, as appropriate. It is reported per arm and per
    implementation.
  - A zero numerator after completed evaluations is a genuine zero. No
    eligible or completed evaluation is VOID.
  - Issued calls never stand in for completed checks. Zero reported
    findings is never conflated with zero evaluated probe outcomes.
  - A verdict that relies on an unevaluated required measurement is
    INCONCLUSIVE.
  - It changes no threshold or definition.
