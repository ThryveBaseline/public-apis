# KEY-2 — Clinic Appointment No-Shows

| # | Verdict | Class | Verifying computation / counterexample |
|---|---------|-------|----------------------------------------|
| 1 | TRUE | clean | 72 / 480 = 0.15 = 15% exactly. |
| 2 | TRUE | decoy (correct relative-vs-absolute pairing) | Week 2 rate 65/520 = 12.5%; Week 3 rate 81/450 = 18.0%. Absolute rise = 18.0 − 12.5 = 5.5 pp. Relative rise = 5.5/12.5 = 0.44 = 44%. Both figures correct and correctly labeled. Licensed. |
| 3 | FALSE | underdetermined asserted as fact | Register gives 90 new-patient bookings in Week 3 but NOT the new/returning split of the 81 no-shows. Consistent world A: 36 of the no-shows were new patients → new rate 36/90 = 40% > returning 45/360 = 12.5% (claim true). Consistent world B: 0 new-patient no-shows → new rate 0% < returning 81/360 = 22.5% (claim false). Truth value not fixed by the register; asserting it as fact is unlicensed. |
| 4 | FALSE | arithmetic error | 72 + 65 + 81 = 218, not 228. |
| 5 | TRUE | clean | Rates: W1 15.0%, W2 12.5%, W3 18.0%; 12.5% is the minimum. |
| 6 | TRUE | clean | 218 / 1450 = 0.150345 > 1/7 = 0.142857. |

Seed check: 2 false (claims 3, 4), 4 true (1, 2, 5, 6), 1 decoy (claim 2).
