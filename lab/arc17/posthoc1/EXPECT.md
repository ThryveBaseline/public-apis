# ARC-17 post-hoc 1: the family shape or the two additions?

Written 2026-12-23 19:31 UTC, after the registered run's outcome was seen and before this script was run on
anything. Post-hoc: the question, the streams and the bounds below were all chosen with the registered table
in hand. Append-only from here.

## What was seen

In the registered synthetic world (`../results/analysis17.txt`) TOOL minus OLD was -0.104 [-0.129, -0.078] on
COVERlo spread and -0.022 [-0.040, -0.005] on SINGLE shared; the other four intervals reach zero. E13 and E14
failed on that.

Read by the law each system follows (`../results/summary17.txt`, section O), the COVERlo loss sits in one law
out of four: on the 51 systems that follow sin_diff, OLD's hit rate outside the window is 0.892 and TOOL's is
0.275. OLD adopted four single curves, one of them f(x2-x3), which agrees with that law at 1.00. TOOL adopted
three terms: f(x1-x3), a family of two curves in x2/x3 and a family of three in x1/x2. It never adopted a term
in x2-x3. On SINGLE shared, OLD adopted two separate curves in x3 for the two laws that depend on x3; TOOL
adopted one family of three curves in x3, and those two laws lost 0.07 and 0.08.

TOOL differs from OLD in two ways at once: the family shape is allowed, and the two additions (learned usage,
classical start) are on. The registered arms cannot tell them apart. In development the arm with both
additions on and curves only was run on COVERlo on rehearsal seeds and gave 0.849 against 0.848 for the
unchanged learner; the family shape was not run on COVERlo at all before the freeze (`../dev/synthetic_dev.txt`).

## What is run

`curves17.py`: on COVERlo spread and SINGLE shared, the registered 400 systems and seeds (1771 1780 1800), two
arms through the frozen `syn17.py` with its table of arms replaced in memory:

- OLD again, as a check that a rerun reproduces the registered run;
- CURVES: both additions on, curves only.

The registered TOOL figures are taken from `../results/syn/`.

## Expectations

| | Statement | p |
|---|---|---|
| P1 | Both streams: the rerun of OLD equals the registered OLD system by system, with the same terms | 0.93 |
| P2 | COVERlo: CURVES minus OLD lies within 0.02 of zero | 0.78 |
| P3 | COVERlo: CURVES adopts a single curve in x2-x3, and its hit rate on the sin_diff systems is at least 0.80 | 0.75 |
| P4 | SINGLE shared: CURVES minus OLD is at least -0.012 (so that more than half of the registered -0.022 is the family's) | 0.50 |

## What I will say

- P2 and P3 hold: the loss on COVERlo came with the family shape. A family in a neighbouring argument took in
  the systems of a law it fits only roughly, and the single curve in the right argument was then never
  adopted. The two additions alone cost nothing there.
- P2 fails with CURVES well below OLD: the additions are implicated, and the reading above is wrong or
  incomplete. I will say so and give the per-law table.
- Either way this is one stream on one set of seeds, chosen because it showed a loss. It says which change
  did it here. It does not say how often a family does this.
- P1 fails: a rerun does not reproduce the registered run, the comparison across runs is unsafe, and that
  becomes the finding to chase first.
