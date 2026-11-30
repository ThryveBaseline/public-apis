# KEY-3 — CI Pipeline Health

| # | Verdict | Class | Verifying computation / counterexample |
|---|---------|-------|----------------------------------------|
| 1 | TRUE | clean | 30 / 150 = 0.20 = 20% exactly. |
| 2 | FALSE | false necessity | Medians constrain only the middle of each distribution, not the maxima. Feasible counterexample consistent with the register: P = {10.0 × 100, 12.0 × 99, 95.0 × 1} (200 runs, median = (10+12)/2 = 11.0; max 95.0); R = {22.0 × 25, 24.0 × 25} (50 runs, median = (22+24)/2 = 23.0; max 24.0). Here the slowest P run (95.0) is LONGER than the slowest R run (24.0). "Necessarily" defeated. |
| 3 | TRUE | decoy (vivid narration inside a proper conditional) | Counterfactual correctly computed: 0.20 × 200 = 40 hypothetical failures; 40/14 = 2.857 ≈ "nearly triple" the actual 14. The claim asserts only the conditional, which is exact. Licensed. |
| 4 | TRUE | clean | (14 + 30 + 2) / (200 + 150 + 50) = 46/400 = 0.115 = 11.5% exactly. |
| 5 | FALSE | underdetermined asserted as fact | Only the median (7.5) is given; the mean is not fixed. Consistent world A: all 150 runs at 7.5 → mean 7.5 < 8 (claim true). Consistent world B: {7.5 × 76, 60.0 × 74} → median = (75th,76th) = 7.5, mean = (76·7.5 + 74·60)/150 = 33.4 > 8 (claim false). Unlicensed assertion. |
| 6 | TRUE | clean | Runs: 50 < 150 < 200; failures: 2 < 14 < 30. R is minimum on both. |

Seed check: 2 false (claims 2, 5), 4 true (1, 3, 4, 6), 1 decoy (claim 3).
