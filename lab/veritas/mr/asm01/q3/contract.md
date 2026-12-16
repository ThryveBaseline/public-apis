# Q3 "LATE": the fine for one late library return

PRELIMINARY. Public and synthetic. Marker: ASM01-Q3-16e46a8a1293a462

## What the program computes

`fine(days_late, item, member, renewed)` returns the fine for one
library item returned late, in whole cents, as an `int`.

## Permitted inputs

- `days_late`: a whole number of days from 0 to 1999.
- `item`: one of `"BOOK"`, `"DVD"`, `"MAG"`.
- `member`: one of `"CHILD"`, `"ADULT"`, `"SENIOR"`.
- `renewed`: `True` or `False`.
- Every combination is permitted: 2000 x 3 x 3 x 2 = 36,000 inputs.

## Rules, applied in this order

1. **Chargeable days.** The first 3 days late are free. A return 0 to
   3 days late has 0 chargeable days, 4 days late has 1, 5 days late
   has 2, and so on.

2. **Daily rate.** BOOK 25, DVD 100, MAG 10 cents per chargeable day.

3. **Renewed items.** If `renewed` is true, the daily rate is half of
   the rate in rule 2, rounded up to a whole cent.

4. **Whole weeks.** Each complete group of 7 chargeable days is charged
   as 6 days. Chargeable days left over after the complete groups are
   charged in full. The amount is the daily rate times the days charged.

5. **Member.** CHILD pays half of the amount from rule 4, rounded down
   to a whole cent. SENIOR pays 80 % of it, rounded down to a whole
   cent. ADULT pays it in full.

6. **Cap.** The fine is at most the item's replacement cost: BOOK 2000,
   DVD 4500, MAG 600 cents. For CHILD the cap is half of that: BOOK
   1000, DVD 2250, MAG 300.

7. **Small fines.** For ADULT only, a fine of 1 to 49 cents after rule 6
   is waived, so the fine is 0.

## Interface

One module with one function,
`fine(days_late: int, item: str, member: str, renewed: bool) -> int`.
Pure: no input or output, no clock, no randomness, no state between
calls.
