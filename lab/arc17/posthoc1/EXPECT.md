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

## Correction (appended 2026-12-23 19:38 UTC)

The time of writing in the first paragraph is a minute late: the clock read 19:30 UTC and the commit that
holds this file (`a5a30d57`) was made at 19:30:32. Recorded in `../CORRECTIONS.md` as well.

## Outcome (appended 2026-12-23 19:38 UTC)

Run once from commit `a5a30d57`, the two streams side by side, started 19:30:34 UTC; about seven minutes
each. Outputs: `COVERlo_spread.json`, `SINGLE_shared.json`, their logs, and `report.txt` from
`python3 -s -B curves17.py report ../results/syn .`.

| | Statement | p | Outcome |
|---|---|---|---|
| P1 | The rerun of OLD equals the registered OLD system by system, with the same terms | 0.93 | **holds** in both streams |
| P2 | COVERlo: CURVES minus OLD within 0.02 of zero | 0.78 | **holds**: +0.001 [-0.002, +0.004] |
| P3 | COVERlo: CURVES adopts a single curve in x2-x3, and hits at least 0.80 on the sin_diff systems | 0.75 | **holds**: f(x2-x3) adopted third, 0.888 |
| P4 | SINGLE shared: CURVES minus OLD at least -0.012 | 0.50 | **holds**: +0.008 [+0.000, +0.015] |

Four of four hold; the probabilities sum to 2.96.

| Stream | OLD | CURVES (additions on, curves only) | TOOL (additions on, curves and families) |
|---|---|---|---|
| COVERlo spread | 0.850 | 0.851 | 0.746 |
| SINGLE shared | 0.322 | 0.329 | 0.300 |

As said above for P2 and P3 holding: **the loss came with the family shape.** With both additions on and the
family shape not allowed, the learner adopts the same four single curves as the unchanged learner on each
stream and is level with it or slightly ahead. The two additions alone cost nothing on these two streams.

What the per-law rows add to the reading I wrote before the run:

- On COVERlo, about three quarters of the family's cost is the law it never reached. The 51 sin_diff systems
  go from 0.888 to 0.275, which is (0.888 - 0.275) x 51 / 400 = 0.078 of the 0.105. That part fits what I
  wrote: the family of two curves in x2/x3 was adopted second with more evidence than the single curve in
  x2/x3 had in the same round of the CURVES arm (577 against 470), it agrees with sin_diff at 0.86, and no
  term in x2-x3 was adopted after it.
- The rest is not that. On exp_ratio the family of three curves in x1/x2 stands in the **right** argument in
  place of the single curve and the hit rate falls from 0.781 to 0.655 (0.017 of the 0.105); on hill4_ratio
  the family of two in x2/x3 costs 0.814 to 0.762 (0.009). On SINGLE shared one family of three curves in x3
  stands in place of two single curves in x3, and the two laws in x3 fall from 0.425 to 0.319 and from 0.341
  to 0.256. So a family predicts worse than single curves even where it holds the right argument. My
  sentence before the run covered only the first mechanism.
- I have not shown why a family in the right argument predicts worse. A family gives each system its own
  coefficients on two or three curves, fitted from eight points, where a single curve gives it one. That is a
  guess at the cause, not a finding.

Limits, as before the run: two streams on one set of seeds, chosen because they showed a loss. This says
which change did it here, not how often a family does this. The evidence rule took the family each time
with cross-fitted evidence above what the single curve had in the same round of the CURVES arm (577 against
470; 617 against 527). The single curve's evidence inside the TOOL arm is not stored. On that comparison the
tool's own measure preferred the shape that predicted worse outside the window.
