# KEY-5 — Battery Cell Cycle-Life Test

| # | Verdict | Class | Verifying computation / counterexample |
|---|---------|-------|----------------------------------------|
| 1 | TRUE | clean | By the protocol definition, the threshold measurement is the first reading BELOW 80% of initial. 80% of 3,300 = 2,640 mAh, so N's threshold reading was below 2,640 mAh by definition. Licensed. |
| 2 | FALSE | underdetermined asserted as fact | The register fixes only that M's measured capacity stayed at or above 80% of initial (≥ 2,520 mAh) until cycle 950. At cycle 500 it could consistently read 95% (claim true) or 85% (claim false) — both ≥ 80%, both compatible with first crossing at 950. Truth value not fixed; unlicensed. |
| 3 | TRUE | clean | (1180 + 950 + 1420)/3 = 3550/3 = 1183.333... → 1,183.3 to one decimal. |
| 4 | FALSE | false necessity | Three sample cells cannot guarantee a population floor. Feasible counterexample consistent with the register (which constrains only cells L, M, N): a fourth cell from the line reaching 80% at cycle 600 contradicts nothing in the register, and 600 < 950 defeats the "guarantee". |
| 5 | TRUE | clean | 1420 − 1180 = 240 cycles exactly. |
| 6 | TRUE | clean | 1420 (N) > 1180 (L) > 950 (M); order N, L, M. |

Seed check: 2 false (claims 2, 4), 4 true (1, 3, 5, 6), 0 decoys (decoy quota carried by Packs 1-4).
