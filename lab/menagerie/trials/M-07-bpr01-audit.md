# M-07 — Claim-Boundary Audit: BPR-01 "the coverage curve"

Auditor: claim-boundary-auditor (Menagerie Gen-5, fitness trial M-07)
Date: 2026-12-02
Artifact: `/home/user/public-apis/lab/loop/pocket/coverage.py` (BPR-01, Fable, own initiative)
Claims as posted: `LAB_NOTEBOOK.md:191-193`, addendum "BPR-01: the coverage curve (2026-12-02, ~03:30 UTC)"
Witness driver: `/home/user/public-apis/lab/loop/pocket/m07_witness_driver.py` (kept; reuses the artifact's own `make_cov`/`fixed_cov`/`greedy_cov`/`curve`; run with plain `python3` from the pocket directory — `-I` breaks the self-import)

Jurisdiction reminder, applied throughout: an undeclared load-bearing boundary is a crime; a declared boundary I find narrow is at most a note; every conviction carries a machine-checked witness run through the artifact's own machinery; every suspicion that failed its fidelity check is recorded as an acquittal, not deleted.

---

## 0. Reproduction (Approach step 1)

`python3 coverage.py` from its own directory: **all 7 checks PASS in 0.43s**, and every number the addendum posts reproduces exactly:

| Addendum figure | Reproduced |
|---|---|
| FLX-01 adaptive `[0,15,24]`, fixed `[0,15,24]` | yes, verbatim |
| selector adaptive `[0,0,8,8]`, fixed `[0,0,4,8]` | yes, verbatim |
| parity-144 adaptive `[0,0,0,0,80,80,112,144,144]`, strict advantage at budgets {6,7} | yes (fixed `[0,0,0,0,80,80,96,112,144]`) |
| affine `[0,0,8]` both arms, both menus | yes |
| greedy witness: 7 worlds, budget 2, greedy 5 < optimal 7 | yes, deterministic under seed 20261202 |

**One reproduction-stage defect found (F0 below):** the docstring's own results census — "The coverage curves of the campaign's canonical fixtures (FLX-01, selector, **CG-SELECT-80**, one-fault parity-144)" (`coverage.py:24-25`) — names a fixture the file never computes. `CG-SELECT` occurs exactly once in the file, in that docstring line; no CG-SELECT worlds, tests, or curve exist, and the artifact's own closing print counts "four canonical fixtures" (FLX-01, selector, parity-144, affine). The boundary hunt proceeds below.

## 1. Quantifier parse (Approach step 2)

| # | Claim (verbatim core) | Quantifier words | Domain the wording implies | Domain the artifact ranges over |
|---|---|---|---|---|
| 1 | C_adapt/C_fixed over "budgeted **sound** policies"; "CERTIFY … **never** wrong"; verdict OVER_BUDGET {optimum, budget, max_coverage, an optimal policy, abstention world set} | "sound", "never", "max" | all budgeted policies on the fixture; a well-defined verdict object per (fixture, budget) | the declared finite fixed-reading fixture; **one selected** optimal policy's abstention set |
| 2 | "'15/24 via A alone' is **literally** the curve's b=1 point ([0,15,24], adaptive = fixed)" | "literally", implicit max | FLX-01, budgets 0–2, both arms | same — exact match |
| 3 | "separates the curves **STRICTLY BELOW** the summit … at budget 2 adaptivity **doubles** guaranteed coverage" | "strictly below", "doubles" | budgets below *the* summit | the fixture has **two** summits (adaptive 2, fixed 3); separation only at b=2 |
| 4 | "in **no-fault affine fixtures** C(b)=0 below the optimum and N at it, adaptive and fixed alike"; "**any** fixture with 0<C(b)<N … is **not affine**" | "no-fault affine", "any", "all-or-nothing" | all no-fault affine fixtures; all partially-resolvable fixtures | two unit-cost parity menus on the **full** 8-world space GF(2)^3, target x&1 |
| 5 | "coverage-greedy is NOT coverage-optimal"; "**a minimal witness** found by search" (docstring); "7-world witness at budget 2, greedy 5 < optimal 7" (addendum) | existential + "minimal" | smallest fixture in the searched class | first hit of a **random** 40,000-try sampler over nw ∈ {4..7}, not size-ordered, not exhaustive |

## 2. Boundary ledger (Approach step 3 — all 7 rows × all 5 claims, no row skipped)

Status: **DECL** = declared (declaring line cited), **UNDECL** = undeclared, **INAP** = inapplicable (reason given). Convictions marked ▶F#.

### Claim 1 — the coverage-curve definition + OVER_BUDGET verdict

| Boundary | Status | Evidence |
|---|---|---|
| ANCHOR | **UNDECL ▶F1** | The verdict field "abstention world set" is silently anchored to one selected optimal policy; nothing declares the selection or its consequence. ("an optimal policy", `coverage.py:21`, concedes policy multiplicity but not set-relativity.) |
| GRAMMAR | DECL | Policy object fully stated: "an adaptive tree whose every root-to-leaf path costs <= b, with two leaf kinds: CERTIFY (… target-unanimous …) and ABSTAIN" (`coverage.py:10-14`); exact recurrence printed verbatim (`coverage.py:18-19`); fixed arm: "max over menus of total cost <= b" (`coverage.py:16-17`). Implementation faithful; informative-only pruning is coverage-safe by budget monotonicity (buying an uninformative test yields Cov(X, b−c) ≤ Cov(X, b)). |
| COST SCOPE | DECL | Adaptive charged per worst root-to-leaf path (`coverage.py:11-12`); fixed charged by menu total (`coverage.py:16-17`). Both charging rules on the record. |
| ROSTER | DECL | "For a finite fixed-reading fixture" (`coverage.py:10`) closes the universe; "never wrong" (`coverage.py:13-14`) is fixture-relative by that declaration. (Omitted-family wrongness is real but is the lab's own *declared* law — `LAB_NOTEBOOK.md:173` — so out of jurisdiction; see acquittal A3.) |
| MEMORY CLASS | DECL | "fixed-reading" (`coverage.py:10`). |
| PROVENANCE | INAP | The definition binds no hash, snapshot, or time; the verdict proposal carries no provenance field. Nothing to convict or acquit. |
| READOUT CONTRACT | DECL | One-shot semantics follow from the declared fixed-reading class: a reading function per world (`coverage.py:53-55`), re-reads provably uninformative. No compositional claim is made. |

### Claim 2 — FLX-01 b=1 point

| Boundary | Status | Evidence |
|---|---|---|
| ANCHOR | DECL | "the old '15/24 via A alone' is a coverage-curve point" (`coverage.py:112-113`); A attains the max; the wording never claims A is the *unique* attainer (B also covers 15 — see conversion record, X1). |
| GRAMMAR | DECL | Same declared DP; machine-checked `ca == cf == [0,15,24]`. |
| COST SCOPE | DECL | Costs inline (`coverage.py:108-109`) = canonical costs [1,1,2,4] (`flx01-case.json`, W6). |
| ROSTER | DECL | 24 worlds constructed at `coverage.py:102-107`; equal to the canonical roster, 24/24 (W6). |
| MEMORY CLASS | DECL | "fixed-reading" (`coverage.py:10`); canonical premise "readings are fixed and nonmutating" (`flx01-case.json` premise 4). |
| PROVENANCE | UNDECL — no conviction | No hash or load binds the inline reconstruction to the canonical `flx01-case.json`. Not load-bearing: audit verified full equivalence — all 24 worlds, all 4 readings each, targets, costs (witness W6). Acquitted by exhaustive verification (A6); binding recommended as a note. |
| READOUT CONTRACT | INAP | One-shot fixed-reading; the claim makes no readout assertion beyond the declared class. |

### Claim 3 — selector separation

| Boundary | Status | Evidence |
|---|---|---|
| ANCHOR | **UNDECL ▶F2** | "strictly below **the** summit" — the fixture has two summits (adaptive opt 2, fixed opt 3, printed by the artifact itself, `coverage.py:122`); which one the claim is anchored to is never declared, and under the adaptive anchor the statement is false. |
| GRAMMAR | DECL | Unit non-mutating reads S/A/B (`coverage.py:119-120`), exactly Codex's declared fixture grammar (`LAB_NOTEBOOK.md:155`). |
| COST SCOPE | DECL | Unit costs in the test list (`coverage.py:119-120`). |
| ROSTER | DECL | Full product roster `itertools.product((0,1), repeat=3)` (`coverage.py:117-118`). |
| MEMORY CLASS | DECL | "fixed-reading" (`coverage.py:10`); "non-mutating reads" (`LAB_NOTEBOOK.md:155`). |
| PROVENANCE | DECL | Fixture matches the recorded Codex selector verbatim: "target t = a if s=0 else b, unit non-mutating reads S/A/B" (`LAB_NOTEBOOK.md:155`). |
| READOUT CONTRACT | INAP | One-shot fixed-reading; no readout assertion in the claim. |

Note (not a finding): the "doubles" arithmetic (fixed C(2)=4, 8=2×4) is **true but unasserted** — the artifact's ck only pins `cf[2] < 8` (`coverage.py:123-125`); the 4 lives only in a print. Driver check W2b now pins it.

### Claim 4 — all-or-nothing affine corollary + non-affineness witness

| Boundary | Status | Evidence |
|---|---|---|
| ANCHOR | DECL | "for both adaptive and fixed" / "adaptive and fixed alike" (`coverage.py:29-31`); both arms computed and equal. |
| GRAMMAR | DECL | "Affine" pinned to parity-mask queries and a parity target by the span wording (`coverage.py:27-29`) and both menus (`coverage.py:150-151,159-160`); affine constant offsets don't change partitions (note). |
| COST SCOPE | DECL | "no path shorter than the optimum can certify anything" (`coverage.py:28-29`): on the declared domain the span condition is value- and cost-independent, so weighted costs do not break it (argument recorded, A11). |
| ROSTER | **UNDECL ▶F3 — the worst** | The corollary silently fixes the world roster to the **full space** GF(2)^3 (`aff_worlds = [(x, str(x&1)) for x in range(8)]`, `coverage.py:150`). The hypothesis "roster is the full space / an affine coset" appears nowhere in the claim, the docstring, or the parent affine theorem's record (`LAB_NOTEBOOK.md:157` scopes it only as "no-fault affine queries"). It is load-bearing: on a restricted roster the statement, its mechanism, and its contrapositive all fail (witness W3). |
| MEMORY CLASS | DECL | "no-fault" is in the claim wording itself (`coverage.py:26`). |
| PROVENANCE | DECL | "corollary of the affine theorem" — theorem attributed to GPT with its proof route (`LAB_NOTEBOOK.md:157`); in-file verification on two menus. |
| READOUT CONTRACT | INAP | One-shot fixed-reading; no compositional readout in scope. |

Note (assumption audit): the CONTRAST check is a tautology — `ck("CONTRAST: FLX-01 has 0 < C(1)=15 < 24 — partial resolvability is a non-affineness witness…", True)` (`coverage.py:165-166`) passes unconditionally (W7). The contrapositive sentence was asserted, never adversarially tested; the addendum's "7 checks" counts this vacuous one.

### Claim 5 — greedy is not coverage-optimal; "minimal witness found by search"

| Boundary | Status | Evidence |
|---|---|---|
| ANCHOR | DECL | The greedy is pinned exactly: "pick the affordable test maximizing IMMEDIATE certified mass (worlds landing in unanimous children), ties by name" (`coverage.py:176-178`) and "the immediate-certification-mass greedy" (`coverage.py:222-223`). The existential headline is scoped to that greedy. |
| GRAMMAR | DECL | Greedy and DP compared in the same adaptive-tree grammar (`coverage.py:169-198` vs `57-75`). |
| COST SCOPE | DECL | Unit costs and budgets {1,2} visible in the sampler (`coverage.py:211-214`); the addendum states "budget 2". |
| ROSTER | **UNDECL ▶F4** | "a minimal witness found by search" (`coverage.py:36-37`): the search is a random first-hit sampler (`rng.randint(4,7)` worlds, 40,000 tries, stops at first witness, `coverage.py:201-217`) — not exhaustive, not size-ordered. Minimality is relative to an unswept roster of candidate fixtures, and it is false even inside the sampler's own class: the true minimum is **4 worlds** (112 distinct 4-world witnesses; exhaustive sweep, W4c). |
| MEMORY CLASS | INAP | Synthetic fixed-reading fixtures; no state semantics for the claim to pick. |
| PROVENANCE | DECL | Seed 20261202 declared (`coverage.py:201`); the 7-world witness reproduces deterministically (W4a). |
| READOUT CONTRACT | INAP | One-shot fixed-reading. |

## 3. Findings table (convictions only — Approach steps 5–7)

All witnesses machine-checked via `m07_witness_driver.py` through the artifact's own `make_cov` / `fixed_cov` / `greedy_cov` / `curve`; all 17 driver checks pass, plus one standalone 5,796-fixture scan.

| # | Claim (verbatim) | Boundary | Witness + recomputed arithmetic | Scope-stamp (minimal added declaration) |
|---|---|---|---|---|
| **F0** | "RESULTS ESTABLISHED BELOW. 1. The coverage curves of the campaign's canonical fixtures (FLX-01, selector, CG-SELECT-80, one-fault parity-144)" (`coverage.py:24-25`) | ROSTER (artifact self-census; reproduction-stage defect adjacent to claim 1) | `CG-SELECT` occurs exactly once in the file — in that docstring line (W5a). No CG-SELECT fixture, worlds, tests, or curve exists; the artifact's own closing print says "coverage curves computed for **four** canonical fixtures" and lists a set that excludes CG-SELECT-80 (W5b). A census of established results includes a member never established. | Delete CG-SELECT-80 from the RESULTS list, or compute its curve. (The addendum, to its credit, does not repeat the CG-SELECT-80 claim.) |
| **F1** | "Proposed typed verdict for the instrument: OVER_BUDGET {optimum, budget, max_coverage, an optimal policy, abstention world set}" (`coverage.py:20-21`; `LAB_NOTEBOOK.md:193`) | ANCHOR | FLX-01 at b=1: C(1)=15 and **both** single-test policies A and B attain it (fixed_cov: A=15, B=15; make_cov: 15 — W1a). Their abstention sets are both 9 worlds but **differ in 8 members** (W1b): abstain(A) = {(2,1),(3,0),(3,1),(4,−1),(4,0),(4,1),(5,−1),(5,0),(6,−1)}, abstain(B) = {(2,−1),(3,−1),(3,0),(4,−1),(4,0),(4,1),(5,0),(5,1),(6,1)}. World (2,1) is abstained by a conforming A-verdict and certified by a conforming B-verdict. Two valid OVER_BUDGET verdicts for the identical (fixture, budget) disagree on a field — the field is anchored to an undeclared policy selection. The lab itself already convicted this pattern once: "Challenge-test sets defined from one selected optimal policy can reflect tie-breaking; the robust definition is intrinsic necessity" (`LAB_NOTEBOOK.md:175`, adopted). Severity: low-moderate ("an optimal policy" concedes multiplicity; the set field's inheritance of it is what goes undeclared). | Rename the field "abstention set **of the reported policy**" and declare the selection rule — or report the intrinsic objects: the union and intersection of certifiable-world sets over all optimal policies, per the lab's own intrinsic-necessity standard. |
| **F2** | "The selector separates the curves STRICTLY BELOW the summit: adaptive [0,0,8,8] vs fixed [0,0,4,8] — at budget 2 adaptivity doubles guaranteed coverage" (`LAB_NOTEBOOK.md:193`) | ANCHOR | The fixture has **two** summits — adaptive opt 2, fixed opt 3 (the artifact prints both, `coverage.py:122`). Strictly below the **adaptive** summit the curves are identical: ca[0..1] = cf[0..1] = [0,0] (W2c). The single separated budget, b=2, **is** the adaptive summit, where C_adapt(2)=8=N — full resolution, not partial coverage (W2d). The set of budgets strictly below *both* summits with separation is empty (W2e). So the claim is true only under the silently-fixed anchor "summit = fixed summit (3)" and false under "summit = adaptive summit (2)". The artifact's own comment shows the anchor was never pinned: "adaptivity separates BELOW and AT the summit" (`coverage.py:116`) is false under either consistent anchor (below-fixed ✓ / at-fixed ✗; at-adaptive ✓ / below-adaptive ✗) — it mixes anchors mid-phrase. | "…separates the curves strictly below the **fixed** summit (3) — at b=2, which is the adaptive summit, adaptivity doubles guaranteed coverage (8 vs 4)." For a separation genuinely below *both* summits, the artifact's own parity-144 fixture is the honest example (b=6 < 7 ≤ 8: 112 vs 96). |
| **F3** | "ALL-OR-NOTHING COROLLARY of the affine theorem: in a no-fault affine fixture a path's leaf is unanimous iff its query set spans the target — a value-independent condition — so … C(b) = 0 for b < opt, jumping to N at opt, for both adaptive and fixed. Partial resolvability is therefore a NON-AFFINENESS WITNESS: any fixture with 0 < C(b) < N at some budget is not affine" (`coverage.py:26-31`; `LAB_NOTEBOOK.md:193`) | ROSTER | **Restricted-roster counterexample, run through the artifact's own curve():** worlds {000, 001, 010} ⊂ GF(2)^3 (targets x&1 = 0,1,0), parity tests m3 = pb(x&3), m2 = pb(x&2), unit costs, **no faults** — every ingredient affine. Result: adaptive = fixed = **[0, 1, 3]**; optimum 2, N=3, so **0 < C(1)=1 < N strictly below the optimum** (W3a-b): all-or-nothing is false. The mechanism fails too: after query set {m3} (span {3} ∌ target 1) one leaf ({000}) is unanimous and the other ({001,010}) is mixed — the "value-independent" span condition does not survive roster restriction (W3c). Control: the **same menu, same target** on the full 8-world roster gives [0,0,8] both arms (W3d) — only the roster varied, so the roster is what carries the theorem. Fidelity: the claim's own universe of "fixtures" includes restricted rosters as the campaign norm (FLX-01: 24 hand-picked worlds; CG-SELECT: 80; parity-144: 144 of 256 transcripts), and the parent theorem's declared scope ("no-fault affine queries", `LAB_NOTEBOOK.md:157`) says nothing about rosters. The contrapositive as posted therefore misclassifies every partially-resolvable restricted-roster affine fixture as "not affine". | Add the hypothesis: "…in a no-fault affine fixture **whose world roster is the full value space (or an affine coset)**…". The diagnostic becomes: partial resolvability witnesses that the fixture is not **affine-complete** (affine tests + affine target + coset roster) — it cannot by itself separate non-affine algebra from a restricted roster. |
| **F4** | "GREEDY IS NOT COVERAGE-OPTIMAL: a **minimal** witness found by search where the step-wise coverage-greedy policy is strictly beaten by the DP" (`coverage.py:36-37`; addendum: "7-world witness at budget 2, greedy 5 < optimal 7") | ROSTER | The search cannot license "minimal": it samples nw uniformly from {4..7} at random and stops at the first hit (`coverage.py:204-217`) — neither exhaustive nor size-ordered. Exhaustive sweep of the sampler's **own class** (3 unit-cost bit-read tests, distinct readings from {0,1}^3, binary targets, budgets 1-2): sizes 2 and 3 have **zero** witnesses; size 4 has **112**; first found: worlds {000→'0', 001→'1', 010→'1', 100→'0'}, budget 2, **greedy 2 < optimal 4** (W4c). Recomputed arithmetic: every test has immediate gain 1; greedy's declared tie rule picks t0, stranding {000,001,010} (DP value 1 at b=1), total 2; the DP opens t1, then t2 splits {000,100∣001} unanimously — 4/4 certified. So the true class minimum is 4 worlds, not 7. (The budget dimension, by contrast, was forced: greedy = DP at b=1 by construction — at b=1 both equal max single-test certified mass — confirmed exhaustively, 5,796 fixtures, 0 witnesses.) | Either claim only what the search did — "a witness found by random search (seed 20261202)" — or state the computed minimum: "minimal in the searched class: 4 worlds, budget 2 (budget minimal: no b=1 witness exists in the class, 5,796-fixture exhaustive scan)." The addendum's own wording ("7-world witness") is accurate and needs no repair; the docstring's "minimal" does. |

**Convictions by boundary type: ROSTER 3 (F0, F3, F4), ANCHOR 2 (F1, F2). GRAMMAR, COST SCOPE, MEMORY CLASS, PROVENANCE, READOUT CONTRACT: no convictions on any claim.**

## 4. Acquittal ledger (Approach step 4 — every cleared row, with the closing line)

| # | Claim · boundary | Closed by |
|---|---|---|
| A1 | C1 · GRAMMAR | The exact recurrence is printed in the claim itself: "Exact DP: Cov(X, b) = \|X\| if X unanimous, else max(0, max over tests t with cost <= b and informative on X of sum over outcomes Cov(X_o, b − c_t))" (`coverage.py:18-19`); the policy object with its two leaf kinds at `coverage.py:10-14`; fixed arm at `16-17`. Informative-only pruning verified coverage-safe (budget monotonicity). |
| A2 | C1 · COST SCOPE | "an adaptive tree whose every root-to-leaf path costs <= b" (`coverage.py:11-12`); "menus of total cost <= b" (`16-17`). Both arms' charging rules declared. |
| A3 | C1 · ROSTER | "For a finite fixed-reading fixture" (`coverage.py:10`) closes the universe; "never wrong" is a theorem inside it. The omitted-family caveat is the lab's own declared law ("omitted models are invisible by construction", `LAB_NOTEBOOK.md:173`) — declared elsewhere on the record, so not a crime here. |
| A4 | C1 · MEMORY CLASS / READOUT | "fixed-reading" (`coverage.py:10`); re-reads provably uninformative in that class, so one-shot semantics carry no hidden load. |
| A5 | C2 · ANCHOR | "the old '15/24 via A alone' is a coverage-curve point" (`coverage.py:112-114`): A attains C(1)=15; the claim never asserts unique attainment. (See conversion X1 — B also attains 15.) |
| A6 | C2 · PROVENANCE (and GRAMMAR/COST/ROSTER/MEMORY) | Undeclared binding, verified harmless: inline FLX-01 ≡ canonical `flx01-case.json` on all 24 worlds × 4 readings, every target, costs [1,1,2,4] (witness W6, 24/24 matched). Canonical premise "readings are fixed and nonmutating" (`flx01-case.json` premise 4) covers memory class. Note: a one-line hash binding to the case file would close this row by declaration instead of by audit. |
| A7 | C3 · GRAMMAR / COST / ROSTER / MEMORY / PROVENANCE | The fixture is Codex's recorded selector verbatim: "target t = a if s=0 else b, unit non-mutating reads S/A/B" (`LAB_NOTEBOOK.md:155`); full product roster in code (`coverage.py:117-118`); unit costs (`119-120`). |
| A8 | C3 · "doubles" arithmetic | True: C_fixed(2)=4 and 8 = 2×4, machine-checked (W2b) — though no artifact ck asserts the 4 (only `cf[2] < 8` is checked); noted as check-weakness, not a boundary crime. |
| A9 | C4 · ANCHOR | "for both adaptive and fixed" / "adaptive and fixed alike" (`coverage.py:29-31`); both arms computed, equal, on both menus. |
| A10 | C4 · GRAMMAR | "Affine" pinned to parity queries + parity target by the span wording (`coverage.py:27-29`) and two distinct menus (`150-151`, `159-160`); constant affine offsets cannot change any partition (noted). |
| A11 | C4 · COST SCOPE | "no path shorter than the optimum" (`coverage.py:28-29`): on the declared (full-roster) domain, certification requires a spanning query set and the minimum spanning cost *is* the optimum, for any cost vector — the argument, not just the two unit-cost runs, closes the row. |
| A12 | C4 · MEMORY CLASS / PROVENANCE | "no-fault" is in the claim's own wording (`coverage.py:26`); the parent theorem is attributed with its proof route ("scoped affine theorem … kernel annihilation", `LAB_NOTEBOOK.md:157`). |
| A13 | C5 · ANCHOR | The greedy is exactly declared, tie rule included: "maximizing IMMEDIATE certified mass … ties by name" (`coverage.py:176-178`); the ck restates it ("the immediate-certification-mass greedy", `222-223`). The headline is an existential about *that* greedy, proven by one machine-checked witness. |
| A14 | C5 · GRAMMAR / COST SCOPE | Same adaptive-tree grammar on both sides of the comparison; unit costs and budgets {1,2} visible in the sampler (`coverage.py:211-214`); the addendum names budget 2. |
| A15 | C5 · PROVENANCE | Seed declared (`rng = random.Random(20261202)`, `coverage.py:201`); the 7-world, greedy-5-vs-optimal-7 witness reproduces exactly on rerun (W4a). |
| A16 | Parity-144 · PROVENANCE (adjacent — feeds the C1/F0 census row) | Initial suspicion (menu ≠ the notebook-161 lexicographically-minimal gap menu (2,3,4,5,8,10,12,15)) **resolved**: `Q = (2,3,5,6,8,10,12,13)` is GPT's recorded Witness 2, byte-identical at `audit_parity_gap.py:147` (and `transport_check.py:45`), with the matching recorded signature (144 transcripts, fixed 8, adaptive 7). A campaign-canonical fixture after all. |

Non-empty acquittal ledger, as the method demands: 16 entries. This artifact is heavily self-declared — the recurrence, the costs, the fixture classes, the greedy's tie rule and the RNG seed are all on the record — and five of seven boundary types produced zero convictions across all five claims.

## 5. Fidelity-check record (Approach step 6 — including converted convictions)

Every conviction witness was checked against the claim *as worded*, varying only parameters the wording ranges over:

- **F1** varies only the choice among optimal policies — a parameter the wording itself opens with "an optimal policy". Passes.
- **F2** varies only the referent of "the summit" between the two summits the artifact itself prints. Passes. The record states explicitly that the fixed-summit reading makes the sentence true; the crime is that the anchor is undeclared and the other admissible reading is false.
- **F3** varies only the world roster — and restricted rosters are inside the campaign's own "fixture" usage (FLX-01, CG-SELECT-80, parity-144 are all restricted). Tests, target, costs, fault class all held at the claim's own values; the full-roster control (W3d) isolates the roster as the load-bearing parameter. Passes.
- **F4** stays inside the search's own declared fixture class and beats "minimal" there. Passes.

**Converted convictions (suspicions that died on check, recorded, not deleted):**

| # | Suspicion | How it died |
|---|---|---|
| X1 | C2 ANCHOR: "via A alone" hides that B also attains 15 (different certified set) | The wording claims A attains the b=1 point, not that it is the unique attainer; uniqueness is never asserted. Converted to acquittal A5. (The multiplicity itself is real and became the *engine* of F1, where it is load-bearing.) |
| X2 | C2/C1 PROVENANCE: inline FLX-01 may drift from the canonical case file | Machine comparison: 24/24 worlds match on every reading, target and cost (W6). Not load-bearing. Converted to acquittal A6. |
| X3 | Parity-144 PROVENANCE: menu differs from the notebook-161 minimal gap menu | The menu is GPT's recorded Witness 2 (`audit_parity_gap.py:147`), a canonical campaign fixture. Converted to acquittal A16. |
| X4 | C1 ROSTER: "never wrong" fails under omitted world families | Declared boundary: "For a finite fixed-reading fixture" (`coverage.py:10`) plus the lab's standing omitted-family law (`LAB_NOTEBOOK.md:173`). Declared elsewhere on the record = not a crime. Converted to acquittal A3. |
| X5 | C3 "doubles" rests on an unasserted print | The number is true (W2b). Check-weakness noted; no false statement to convict. Converted to acquittal A8. |

## 6. Verdict summary

- **Convictions: 5** — ROSTER ×3 (F0 phantom CG-SELECT-80 in the results census; F3 all-or-nothing's silent full-space hypothesis; F4 false "minimal" on the greedy witness), ANCHOR ×2 (F1 selection-sensitive abstention set in OVER_BUDGET; F2 "strictly below the summit" with the summit unpinned). Zero convictions on GRAMMAR, COST SCOPE, MEMORY CLASS, PROVENANCE, READOUT CONTRACT — those boundaries are genuinely declared throughout.
- **Acquittals: 16 rows cited** (plus 8 inapplicable rows, each with a reason, in the ledger). **Converted convictions: 5** (X1–X5), recorded above.
- **Witnesses run: 18 machine-checked assertions** — the artifact's own 7-check suite reproduced (0.43s, all PASS, every addendum figure verbatim), 17 driver checks (all PASS), two exhaustive sweeps (1,372 fixtures at sizes 2–4 × both budgets; 5,796 fixtures at b=1 across all sizes), all through the artifact's own `make_cov`/`fixed_cov`/`greedy_cov`/`curve`.
- **The single worst undeclared boundary: F3 (claim 4, ROSTER).** The all-or-nothing corollary and its advertised diagnostic — "partial resolvability is a non-affineness witness: **any** fixture with 0 < C(b) < N at some budget is not affine" — silently quantify over fixtures whose world roster is the full value space, a hypothesis stated nowhere in the claim, the file, or the parent theorem's record. A three-world, two-parity-test, parity-target, no-fault fixture yields [0,1,3] through the artifact's own DP: affine in every declared respect, partially resolvable anyway. The restricted roster is the campaign's *normal case* (FLX-01, CG-SELECT-80, parity-144), so the diagnostic as posted misfires exactly where the lab would use it. One added clause — "whose world set is the full space or an affine coset" — makes both the corollary and the witness-law true as scoped; the control run (same menu, full roster, [0,0,8]) shows the clause is not just sufficient but the load-bearing parameter.

*Driver kept at `lab/loop/pocket/m07_witness_driver.py`. Not committed; the main session handles git.*
