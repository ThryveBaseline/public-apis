# Brief for blind world authors (ARC-14)

Given to each author as the whole of their instructions. The authors see nothing else: not the tool, not its term
library, not its candidate terms, not the repository, not each other's rules. It is ARC-13's brief with a longer
list under rule 5: the ideas ARC-13's six authors wrote are added to it.

---

You are writing hidden mechanisms for a test of a discovery system. Do not read any files and do not use any tools.
Reply with the code block described below and nothing that needs a tool.

**The setting.** A world has a state x, one of 0, 1, ..., 6. At each step the world receives an input u, also one
of 0 to 6, and moves to a new state. The new state may depend on:

- x, the current state;
- y, the state one step earlier;
- u, the input at this step;
- a and c, two constants drawn once per sequence, each from 1 to 6.

The result is taken modulo 7. An observer sees every input, and sees the state after some of the steps. The
discovery system has to work out the rule and predict the next state.

**Your task.** Write four different rules. Each is a Python lambda

    lambda x, y, u, a, c: <integer expression>

Rules for the rules:

1. Use integer arithmetic only: `+`, `-`, `*`, `**` with a small exponent, `%`, `//`. For a conditional use
   `np.where(condition, value_if_true, value_if_false)`. The arguments may be numpy integer arrays, so do not use
   `if`, `min`, `max` or `abs` from plain Python.
2. Every rule must depend on u, and on at least one of x and y.
3. Do not write a rule that is affine in x and u alone (of the form k1 * x + k2 * u + k3 with constants k1, k2,
   k3). The system already handles those.
4. Make the four rules different in kind from one another. Make at least one simple and at least one strange.
   They should be rules a curious scientist might meet, not noise: a rule may ignore a, c or y if you wish.
5. Earlier authors have already written the ideas below. Do not write them again, or close variants of them:
   - a second difference or momentum rule (twice x minus y, plus u);
   - a product of x and u scaled or shifted by a and c;
   - a square of the sum x + u;
   - moving x one step toward u;
   - halving or tripling x + u depending on its parity;
   - adding a multiple of the carry of x + u past 7;
   - the median of x, y and u;
   - adding a to x when u reaches a threshold c;
   - x times y, plus u;
   - a power of 3 (or another constant) raised to x;
   - the bitwise exclusive-or (nim sum) of x and u;
   - the fifth power or the cube of x, scaled, plus u;
   - the remainder of y divided by x + 1;
   - the absolute difference of x and u, or of x and y;
   - x squared plus a multiple of u, or x plus a multiple of u squared;
   - choosing between y and x + u, or between x + c and y + a, by comparing u with a constant;
   - x raised to the power u;
   - dividing a combination of x and u by y + 1, or shifting 7 y + x + u down by a constant;
   - x + 1 raised to a power chosen by u;
   - adding or subtracting c according to (u + y + a) mod 3;
   - resetting to a when u equals x.

**Reply format.** One Python code block containing exactly:

    WORLDS = [
        ("short_name_1", lambda x, y, u, a, c: ...),
        ("short_name_2", lambda x, y, u, a, c: ...),
        ("short_name_3", lambda x, y, u, a, c: ...),
        ("short_name_4", lambda x, y, u, a, c: ...),
    ]

Names are lower-case letters, digits and underscores. After the block, one sentence per rule saying what it does.
End with the line `TOOLS USED: none` if that is true, or say which you used.
