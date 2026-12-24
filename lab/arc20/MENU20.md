# The menu

Each case is a fleet of subjects followed week by week through part of one year. For every subject you are
shown its first five weekly observations of an outcome. Predictions are wanted for every later week up to the
last one named in the case file, far beyond what is shown. The same subjects were also observed over the same
calendar weeks one year earlier. Those earlier values are not shown to you, but one of the answers below
uses them.

You choose how the predictions are made: one of two plain mechanisms, or a law shape. Choose exactly one
answer for each case.

## Two plain mechanisms

| answer | what it does |
|---|---|
| persist | every subject stays at its last known value in every later week |
| seasonal | every subject repeats the course it took over the same weeks one year earlier, brought to this year's level: shifted (or, where the outcome is a ratio to the subject's own mean, rescaled) so that its mean over the five known weeks equals this year's. Where the outcome cannot be negative, the repeated course is then not let below zero. A subject without values from the year before stays at its last known value; the case file says how many subjects have them |

For these two, write the answer in the `family` column and leave the dial empty.

## A law shape

The input is rescaled to u, which runs from 0 at the lowest input value in the whole record to 1 at the
highest (on a logarithmic scale where the case file says so). The case file tells you at what u the shown
observations end.

A numeric fitter will model the outcome of subject i as

    level_i + slope_i * g(u)   (plus noise and a small slow drift for each subject)

with levels and slopes pooled across the fleet. You choose g, the shape. The fitter finds the levels and
slopes from the shown observations, so g only has to get the curvature right over the whole range from
u = 0 to u = 1. A negative slope turns a rise into a fall, so "rises and flattens" also covers "falls and
flattens".

| family | dial values allowed | g(u) | what it means |
|---|---|---|---|
| line | (none) | u | keeps going at the same rate over the whole range |
| sat | 0.03, 0.06, 0.1, 0.2, 0.4, 0.8 | -exp(-u/c) | fast at first, then flattens to a ceiling; about two thirds of the way after c, nearly flat after 3c |
| mm | 0.03, 0.06, 0.1, 0.2, 0.4, 0.8 | u/(u+c) | like sat but approaches its ceiling slowly; half way at u = c |
| pow | 0.25, 0.5, 0.75, 1.5, 2.0, 3.0 | u^c | below 1: slows down but never flattens; above 1: speeds up |
| log | 0.01, 0.03, 0.1, 0.3 | log(u+c) | slows down but never flattens; a smaller c puts more of the change at the start |
| logis | m in 0.1, 0.25, 0.5 and s in 0.05, 0.1, 0.2 | 1/(1+exp(-(u-m)/s)) | S-shaped: flat, then a rise centred at u = m of width about 4s, then flat |
| exp | 0.3, 0.6, 1.0 | exp(u/c) | speeds up throughout; a smaller c is more explosive |

That is 35 shapes, and 37 answers with the two mechanisms.
