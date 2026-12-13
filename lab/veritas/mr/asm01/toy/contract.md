# P0 "FARE": a toy, for testing the pool tools

A throwaway. It is not part of the benchmark, it shares nothing with P1 or
P3, and no result on it is evidence about any reader.

## What the program computes

`fare(a, b, age, peak)` returns the price of one journey as a string of
decimal digits.

## Permitted inputs

- `a`, `b`: zones, whole numbers from 1 to 6.
- `age`: a whole number from 0 to 99.
- `peak`: 0 or 1.
- Every combination is permitted: 6 x 6 x 100 x 2 = 7,200 inputs.

## Rules, applied in this order

1. The distance is the difference between the two zones, taken as a
   positive number. The base price for distances 0 to 5 is 2, 2, 3, 4, 5, 6.
2. If `peak` is 1 and the distance is 2 or more, add 1.
3. A traveller under 5 pays 0 and no later rule applies.
4. A traveller aged 5 to 15 pays half, rounded up.
5. A traveller aged 65 or more pays half, rounded down, but only when
   `peak` is 0.
6. No price is above 6. A price above 6 becomes 6.

## Interface

One module with one function, `fare(a: int, b: int, age: int, peak: int) -> str`.
Pure: no input or output, no clock, no randomness, no state between calls.
