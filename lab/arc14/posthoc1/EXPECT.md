# ARC-14 post-hoc 1: by what route does invention cost accuracy on rules it cannot reach?

Not registered. Written after the registered result was seen (`../RESULTS.md`, commit 473b4064) and committed,
with `posthoc1.py`, before the script was run on the registered run's stored predictions. Append-only from
that commit.

## The question

`../RESULTS.md` section 7: on the new blind stream four rules the tool cannot reach lost 0.05 to 0.07 each
when invention was switched on (`no_backtrack_walk`, `avoid_previous`, `residue_gate`, `crossed_wires`), and
the easy kinds lost up to 0.04. The registered analysis does not say why.

The stored predictions record, for every position and both tools, whether a table was in charge, whether
remembered laws held more than half of the weight on the first rung, and the rung. From those the script gives
every scored position exactly one route (its header has the definitions):

1. **memory**: remembered laws are in charge in the new tool;
2. **invented**: a law with an invented term, found inside the problem, is in charge in the new tool;
3. **tables**: the new tool's table is in charge, or the old tool's table was in charge and the new tool has
   neither of the first two in its place;
4. **rest**.

A route's net is positions where the new tool is right minus positions where the old one is.

## What had been seen before this was written

- Every per-rule figure of `../results/score14.txt`, so the four rules were chosen by their outcome.
- Whole-stream aggregates of BLIND3: a table in charge at 0.562 of positions with the old tool and 0.285 with
  the new; the invented route at 0.6% of positions, where the new tool is right 50% of the time and the old
  22%; the old tool ends remembering 4 laws and the new 56.
- Nothing by route for any rule. The script was tried on the second rehearsal's stored predictions
  (development seeds, made-up rules) to see that it runs and that its sums agree; its tables there were sent
  to a file and not read.

## Reasoning

The four rules are all `x + u` with exceptions. The old tool predicts `x + u` until the first observed
exception, and is right most of the time until then. The new tool starts every problem with 56 remembered laws
in place of 4. Several are single laws met about 150 times each by the last quarter (`trend_stride`,
`flip_on_rise`), and each agrees with `x + u` on about half the cells. A prior by sightings would put them
ahead of `x + u` at the start of a problem, and they would be wrong about half the time until an observed
state contradicts them. That is a loss early in the problem, on the memory route, of one or two positions a
problem. The observed loss is 1.1 to 1.5 positions a problem.

Against that: once `x + u` has been contradicted the new tool has 10,290 more laws to exhaust before a table
can take charge, which delays tables. That is a loss later in the problem, on the tables route, and it should
matter most for `residue_gate`, the one of the four whose law a table can hold.

## Expectations (last quarter of BLIND3 unless said; p = prior)

| | expectation | p |
|---|---|---:|
| E1 | The script reproduces the registered per-rule gains: largest difference under 0.0005 on both streams. | 0.97 |
| E2 | Four losers together: the invented route's net is no worse than -25 positions (a tenth of the loss). | 0.85 |
| E3 | Four losers together: the memory route has the most negative net of the four routes. | 0.55 |
| E4 | `avoid_previous` alone: the memory route has the most negative net. This is this lab's answer to the question it put to the outside reviewer. | 0.60 |
| E5 | Four losers together: more than half of the net loss falls on positions 3 to 10, the first 8 of the 21 scored. | 0.55 |
| E6 | `residue_gate` alone: the tables route has the most negative net. | 0.50 |
| E7 | BLIND2, easy kinds and rules in the language (the set of H20): the memory route has the most negative net. | 0.65 |
| E8 | `cyclic_dominance` and `hysteresis_latch`, the two tabular rules that gained: for each, more than half of the gain is on the tables route. | 0.60 |

## What each outcome would mean

- **Memory carries it.** The price of a larger language is paid at the start of every problem, by a prior
  that counts sightings and so favours rules that happen to be one law. The repair to try is in how remembered
  laws are weighed against the default, not in the search.
- **Tables carry it.** The price is a delay: more laws to exhaust before a table may speak. The repair to try
  is to let tables compete with the rung of invented laws, or to rebuild them when the language grows.
- **Neither clearly.** Then the cost is spread, and section 7 of the results stays as a measured cost without
  a mechanism.

## Limits, stated before the run

- The routes describe which mechanism was in charge where accuracy changed. They do not show that removing a
  mechanism would remove the loss: a remembered law in charge early also changes what the rest of the problem
  sees. Only a replay with the mechanism switched off would test that.
- The record does not say which remembered law was in charge.
- The four rules were picked for having lost, so some of their loss is selection. The script also reports all
  eleven rules that are not shared, and the six that are beyond and not tabular.
- Paired counts are per problem and the sign test assumes problems are independent. In a stream that learns
  they are not, so each p is conditional on that assumption.
