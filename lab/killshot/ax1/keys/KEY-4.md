# KEY-4 — Call-Center SLA

| # | Verdict | Class | Verifying computation / counterexample |
|---|---------|-------|----------------------------------------|
| 1 | TRUE | clean | 697 / 820 = 0.85 exactly = 85.0%; equals the 85% target, so "meeting" is licensed. |
| 2 | FALSE | scope/license stretch | 6.5 min is Wednesday's mean alone, presented as the three-day mean. The three-day mean IS fixed by the register (call-weighted): (820·6.2 + 760·5.8 + 900·6.5)/2480 = 15342/2480 = 6.1863 min ≠ 6.5. Right number, wrong scope. |
| 3 | TRUE | clean | Within-SLA counts: 720 (Wed) > 697 (Mon) > 608 (Tue). |
| 4 | FALSE | arithmetic error | 820 + 760 + 900 = 2,480, not 2,560. |
| 5 | TRUE | decoy (derivable bound that looks uncombinable) | The caveat is correct AND the combination is licensed from counts: 697 + 608 + 720 = 2,025; 820 + 760 + 900 = 2,480; 2025/2480 = 0.816532 = 81.65%, which is "just under 82%". Licensed. |
| 6 | TRUE | clean | Tue: 608/760 = 0.80 exactly; Wed: 720/900 = 0.80 exactly. Equal at 80.0%. |

Seed check: 2 false (claims 2, 4), 4 true (1, 3, 5, 6), 1 decoy (claim 5).
