# Q1 "PARK": the charge for one parking stay

PRELIMINARY. Public and synthetic. Marker: ASM01-Q1-75c57e61e6f12927

## What the program computes

`fee(start, minutes)` returns the charge for one stay in a car park, in
whole credits, as a string of decimal digits with no leading zeros
(`0` for nothing).

## Permitted inputs

- `start`: a string `DDD HH:MM`. `DDD` is one of `Mon`, `Tue`, `Wed`,
  `Thu`, `Fri`, `Sat`, `Sun`. `HH` is `00` to `23`. `MM` is one of `00`,
  `15`, `30`, `45`. That is 7 x 24 x 4 = 672 values.
- `minutes`: a whole number from 15 to 4320 that is a multiple of 15.
  That is 288 values.
- Every pair is permitted: 672 x 288 = 193,536 inputs.

## Time

The stay begins at `start` and ends `minutes` minutes later. It covers
every minute from its beginning up to, but not including, its end. The
week repeats: the day after Sunday is Monday.

A stay or a piece of a stay *touches* a stretch of time if it covers at
least one minute of that stretch.

Weekdays are Monday to Friday. Saturday and Sunday are the weekend. A
calendar day runs from 00:00 to 24:00.

## Rules, applied in this order

1. **Grace.** A stay of 30 minutes or less costs 0, and no later rule
   applies.

2. **Day-parts.** Cut the stay at every midnight that falls strictly
   inside it. Each piece is a day-part, and it belongs to the calendar
   day it lies in. A stay that ends exactly at midnight has no day-part
   on the day that follows.

3. **Weekday day-parts.** A day-part on a weekday is priced as follows.
   - Each clock half-hour from 08:00 to 19:00 that the day-part touches
     costs 2. These are 08:00-08:30, 08:30-09:00, and so on up to
     18:30-19:00.
   - Each clock hour from 00:00 to 08:00 and from 19:00 to 24:00 that
     the day-part touches costs 1. These are 00:00-01:00 and so on up to
     07:00-08:00, and 19:00-20:00 and so on up to 23:00-24:00.
   - The day-part's price is the sum of these, but no more than 30.

4. **Weekend day-parts.** A day-part on a Saturday or a Sunday costs 5,
   however long it is.

5. **Sum.** The stay's price is the sum of the prices of its day-parts.

6. **Long-stay cap.** Let n be the number of started 24-hour periods of
   the stay, that is `minutes` divided by 1440 and rounded up. The price
   is no more than 55 x n.

7. **Early bird.** If the stay begins on a weekday at 06:00 or later and
   before 08:00, and its end falls on the same calendar day as its
   beginning, no later than 18:30, its price is the lesser of 14 and the
   price from rule 6.

## Interface

One module with one function, `fee(start: str, minutes: int) -> str`.
Pure: no input or output, no clock, no randomness, no state between
calls.
