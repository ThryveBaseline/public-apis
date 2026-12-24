# The menu of law shapes

Each case is a fleet of subjects. For every subject you are shown its first few observations of an outcome
against an input. Predictions are wanted for the rest of the input's range, far beyond what is shown.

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

That is 35 shapes. Choose exactly one for each case.
