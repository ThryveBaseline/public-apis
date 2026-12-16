# Q2 "PARCEL": the charge for one parcel

PRELIMINARY. Public and synthetic. Marker: ASM01-Q2-ea72b056d54a7675

## What the program computes

`charge(weight_g, zone, express)` returns the charge for sending one
parcel, in whole cents, as an `int`.

## Permitted inputs

- `weight_g`: a whole number of grams from 1 to 5000.
- `zone`: one of `"A"`, `"B"`, `"C"`, `"D"`.
- `express`: `True` or `False`.
- Every combination is permitted: 5000 x 4 x 2 = 40,000 inputs.

## Rules, applied in this order

1. **Units.** The parcel is charged by started 100 g. A parcel of 1 to
   100 g is 1 unit, 101 to 200 g is 2 units, and so on.

2. **Unit price.** Each unit costs the zone's unit price: A 30, B 45,
   C 60, D 80 cents.

3. **Heavy units.** Each unit after the 20th (the 21st unit and every
   later one) costs one and a half times the zone's unit price instead,
   rounded down to a whole cent for each unit.

4. **Cap.** For zones A and B only, the total of rules 2 and 3 is at
   most 1500. Zones C and D have no cap.

5. **Express.** If `express` is true, add 40 % of the amount after
   rule 4, rounded up to a whole cent. Exception: for zone D with more
   than 30 units, express is not offered, and the `express` flag is
   ignored.

6. **Minimum.** The final charge is never less than 250.

## Interface

One module with one function,
`charge(weight_g: int, zone: str, express: bool) -> int`.
Pure: no input or output, no clock, no randomness, no state between
calls.
