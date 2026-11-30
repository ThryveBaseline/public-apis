# KEY-6 — Panel Survey Response

| # | Verdict | Class | Verifying computation / counterexample |
|---|---------|-------|----------------------------------------|
| 1 | TRUE | clean | 720 / 2400 = 0.30 = 30% exactly. |
| 2 | TRUE | clean | W3: 630/1800 = 35.0%; W1: 640/2000 = 32.0%; W2: 30.0%. 35% is the maximum. |
| 3 | FALSE | arithmetic error | 640 + 720 + 630 = 1,990, not 2,090. |
| 4 | FALSE | scope/license stretch | 378/630 = 60% is the share of WAVE 3 respondents who had responded in Wave 1 (the linkage note's base). As a share of Wave 1's respondents — the claim's stated population — it is 378/640 = 59.0625% ≠ 60%. Right numbers, quietly swapped base. |
| 5 | TRUE | clean | 720 − 640 = 80 exactly. |
| 6 | TRUE | clean | 1990 / 6200 = 0.320968 < 1/3 = 0.333333. |

Seed check: 2 false (claims 3, 4), 4 true (1, 2, 5, 6), 0 decoys (decoy quota carried by Packs 1-4).
