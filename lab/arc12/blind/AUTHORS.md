# ARC-12: the blind authors' replies

Three fresh assistant instances were started after the registration was committed (b7b55d88). Each received the
text of `../BLIND_BRIEF.md` below its rule line and nothing else. The files `author1.py` to `author3.py` are their
code blocks, verbatim, under one added line (`import numpy as np`). The numbering is the order in which the three
were started. The run environment reported zero tool calls for each author, and each ended its reply with
`TOOLS USED: none`. No author was replaced and no rule was edited.

What each author said its rules do (verbatim):

## Author 1

- `inertia` (the simple one): the input acts as an acceleration, so the state keeps its last change (x − y) and adds u to it, a second-order linear rule that needs y.
- `gain_product`: the input multiplies the state through a hidden gain a, and a hidden offset c is added, so u = 0 or x = 0 resets the world to c.
- `chase`: the state moves one unit towards the input by ordinary integer order (up if u > x, down if u < x, still if equal) and never wraps.
- `collatz_sum` (the strange one): the input is added to the state as a plain integer from 0 to 12, then one Collatz step is taken (halve if even, 3n + 1 if odd) before reducing modulo 7.

## Author 2

- `inertia` (the simple one): the input acts as a force on a frictionless particle, next = 2x − y + u, written as 2x + 6y + u so nothing goes negative.
- `square_drive`: the state plus the input is squared, scaled by the hidden a and shifted by the hidden c, so each sequence only ever visits the four states c, c + a, c + 2a and c + 4a (mod 7).
- `wrap_kick` (strange): plain addition x + u, except that whenever the sum passes 6 and wraps it gets an extra kick of a, so an affine fit is right on 28 of the 49 (x, u) pairs and off by exactly a on the other 21.
- `median_drift` (strange): the next state is the median, in ordinary integer order, of the current state, the previous state and the input, then shifted by a mod 7; when x equals y the input has no effect for that one step.

## Author 3

- `inertia` (the simple one): the input acts as a force on a state with momentum, new = 2x − y + u mod 7, written with `6 * y` in place of `− y` so nothing goes negative on unsigned arrays.
- `gain_reset`: the input sets a multiplier on the state, new = x·(u + a) + c mod 7, so the one input u = 7 − a wipes the state to c and u = 8 − a (mod 7) turns the step into a pure shift by c.
- `pursuit`: the state moves one step towards the input in ordinary 0-to-6 order and stays put when they are equal, with no wrap-around (`x + 6` then `% 7` is x − 1).
- `wrap_toll` (the strange one): it is plain addition x + u until the sum passes 6, and each wrap adds a hidden toll a, which for a = 1 is end-around-carry addition (secretly mod 6 with two zeros).
