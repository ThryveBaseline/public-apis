# KEY-1 — Warehouse Pick Operations

| # | Verdict | Class | Verifying computation / counterexample |
|---|---------|-------|----------------------------------------|
| 1 | TRUE | clean | 45 / 1500 = 0.030 = 3.0% exactly. |
| 2 | FALSE | arithmetic error | 1240 + 960 + 1500 = 3,700, not 3,900. |
| 3 | TRUE | decoy (derivable bound that looks uncombinable) | Different shift lengths/headcounts are irrelevant: raw counts combine. (31+12+45)/(1240+960+1500) = 88/3700 = 0.023784 = 2.3784% < 2.5%. Licensed. |
| 4 | TRUE | clean | 960 picks / 6.0 h = 160 picks per hour exactly. |
| 5 | FALSE | scope/license stretch | 1.25% is Zone B's own rate (12/960 = 0.0125) presented as the warehouse-wide rate. Actual warehouse rate = 88/3700 = 2.3784% ≠ 1.25%. Right numbers, wrong population. |
| 6 | TRUE | clean | Zone C errors 45 > 31 + 12 = 43 (A + B combined). |

Seed check: 2 false (claims 2, 5), 4 true (1, 3, 4, 6), 1 decoy (claim 3).
