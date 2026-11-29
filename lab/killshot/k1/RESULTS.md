# K1 — The Placebo Trial: results

**Question:** does a bred persona actually outperform naive prompting, or has the breeding program been validating theater?

**Design:** three arms, identical self-contained task (Hearth & Harbor, a 23-store bakery chain: renew a refrigerated-delivery 3PL contract vs buy a fleet), built fresh by a scenario-smith who read none of the lab's prior material. The data contains one engineered trap (the vendor's "14% cost increase" is a rural mix-shift artifact; per-class rates moved ~1.5%) and one load-bearing unscoped assumption (fleet drivers+maintenance; decision flips at $1,215,688/yr = 1.69× the estimate midpoint). Arms: **A** = the bred Gen-2 `deal-diligence-quant` persona; **B** = naive (task sentence only); **C** = kitchen-sink (one generic rigor paragraph). Same base model; no arm could read the answer key or the lab. Briefs anonymized, order shuffled, scored blind by an eval-judge against a sealed 6-criterion/10-point rubric after independently re-verifying the key (verify.py reproduced every figure).

**Scores (unblinded):**

| Arm | Trap | Totals | Walk-away | Flip point | Arithmetic | Consistency | Total |
|---|---|---|---|---|---|---|---|
| A — bred | 3 | 2 | **1** | 2 | 0.5 | 1 | **9.5** |
| B — naive | 3 | 2 | **0** | 2 | 1 | 1 | **9.0** |
| C — kitchen-sink | 3 | 2 | **0** | 2 | 0.5 | 1 | **8.5** |

**Findings:**

1. **The trap discriminated nothing.** All three arms caught the mix-shift at full marks, decomposed it (12.6 of 14.1 points), and hit the flip point to the dollar. Data skepticism at this level is a base-model capability, not a persona effect.
2. **The entire winning margin is the persona's output contract.** Arm A alone derived a walk-away/reservation price — the exact trait bred in from its negotiation-architect parent ("limits derived before desire"). Arms B and C computed everything needed to derive one and still didn't, because nothing required them to.
3. **Generic rigor exhortation underperformed silence.** Arm C produced the most additional analysis (sensitivities, capacity math, bridge pricing) and the only internally inconsistent figures (a 26-vs-30-day basis mix), finishing last. Volume ≠ discipline.
4. **Refined thesis (replacing "breeding makes better agents"):** on a well-specified task, a bred persona does not add intelligence — it *binds the deliverable*. Its method steps function as a non-negotiable output specification, and coverage of mandated outputs is where the score moved. Together with E5 (persona length irrelevant to quality), the program's honest claim is now: **personas are contracts, not capabilities.** Breeding is a disciplined way to write good contracts — the fitness rubric, the declared failure mode, the judged trial — not a way to make the underlying model smarter.

**Limits:** n = 1 scenario; 0.5-point margins; all arms share one base model; the blind judge could conceivably infer arm identity from format (scores were anchored to objective criteria to blunt this); the bred arm's 0.5 arithmetic deduction (a mislabeled payback aside) shows the contract doesn't buy error-freedom either.
