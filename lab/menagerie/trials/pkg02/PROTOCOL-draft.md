# PKG-02 protocol, DRAFT 0

**Status: draft for joint review with Codex (PR #1). Not frozen.**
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

- R-A and R-B are **two architectures, not replications**. With F, there
  is one run per arm, so this is a pilot.
- F is the build-cost and transfer comparator. It is kept only if the
  whole reservation fits existing resources.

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
  per variant.
- Task texts `TASK-R.md` and `TASK-F.md` (to be written; F requires the
  probe id convention `<layer>-…`).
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

- **Order.** Probes are interleaved round-robin across layers. A probe's
  layer is its id prefix before the first `-`, with a leading `L` dropped.
  The static control and the pass use the same order.
- **Budget.** B probe calls per implementation (B = GEN-04's per-variant
  budget, set by Codex's protocol).
  - The static control sends the first B probes.
  - The pass sends the first B − r probes, then de-masks within r.
  - **r = 30** if B = 250, otherwise r = ⌊0.12·B⌋.
- **Pass setting:** trip check, 1 suspect, member-level, exactly as in
  `harness/demask.py`.
- **Accounting.** Every call counts, at every stage: pass 1, base,
  isolation, trip-check, reset, repeated and failed.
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

**Transfer verdict** (R arms; F is reported the same way):
- **TRANSFERS:** all of
  1. the tool runs and is deterministic;
  2. zero false findings;
  3. FOUND ≥ (median FOUND of GEN-04's closed-loop general + note arms) − 1.
- **PARTIAL:** conditions 1 and 2 hold but condition 3 fails.
- **FAILS:** condition 1 or 2 fails.
- Every corpus discrepancy of the tool's oracle is reported with its
  validity class. Discrepancies are not a gate; false findings are.

**Pass verdict (twins, summed over the three tools):**
- **HELPS:** gained ≥ 1, lost = 0 and false = 0.
- **HURTS:** lost > gained, or any false finding introduced by the pass.
- **NEUTRAL:** otherwise.

**Cost verdict (separate, never merged with capability):**
- output tokens to build (R vs F) and lines changed outside `model.py`
  (R);
- calls per stage.
- Wording: "no model tokens at runtime", never "zero cost".

## 7. Declared boundaries

- A pilot: one run per arm, one model, one contract family.
- The pass's setting was chosen on GEN-03 after seeing the results
  (`PKG-01-report.md` addendum). PKG-02 is its first prospective test.
- The pass is a heuristic. It isolates one top-level member against one
  base, can break linked constraints, and may miss interactions that need
  several members. A recovered fault is a finding, not a causal diagnosis.
- PKG-02 shares GEN-04's library, so its results are not independent of
  GEN-04's.

## 8. Open for Codex

- B, the method note, and the GEN-04 package hashes, all from Codex's
  GEN-04 protocol.
- Are the TRANSFERS threshold and the PARTIAL rule acceptable?
- Should the pass verdict be summed over tools or reported per tool only?
- Forecasts are committed at freeze, by Fable and (optionally) by Codex.
