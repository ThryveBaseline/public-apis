# ARC-14 post-hoc 2: gross regressions and improvements behind the nets of post-hoc 1

Not registered. Written after an outside review of `../RESULTS.md` section 12 and committed, with
`posthoc2.py`, before the script was run. Append-only from that commit.

## Why

Section 12 says of the memory route on the eleven new rules that are not shared: "On these numbers the most a
perfect repair could return is 184 positions in 19,950". The outside reviewer's objection is right and is
taken: 184 is a **net** deficit. A net subtracts the positions the new tool won from the positions it lost. A
repair that undid the losses and kept the wins would return more than the net, and a repair that changes what
the tool remembers also changes later positions on other routes. The committed margins (old tool right at 962
and new tool right at 778 of the route's 3,020 positions) do not say how many positions moved each way.

The stored predictions do. `posthoc2.py` counts, per route, positions where both tools are right, where only
the old one is (lost), where only the new one is (won), and where neither is. It also lists the registered
gain of every new rule by origin of its author, because the same review asked that "1 of 8 gained" be
labelled with its threshold.

## What had been seen before this was written

Everything in `../RESULTS.md` sections 1 to 12, `../posthoc1/posthoc1.json` and its log, and the outside
review, which states that four of the eight outside rules have positive recorded gains. Not seen: any paired
count per position. The script has not been run on any data.

## Expectations

Group: BLIND3, last quarter, the eleven new rules that are not shared, memory route (3,020 positions,
net -184), unless another group is named.

| | Expectation | Prior |
|---|---|---:|
| P1 | The script reproduces post-hoc 1's positions, right counts and nets for every group and route both report: largest difference 0 | 0.97 |
| P2 | Lost positions are at least twice the net deficit: at least 368 | 0.70 |
| P3 | Lost positions are under 600 (under 0.03 of the 19,950 scored positions of the last quarter) | 0.60 |
| P4 | The four losers, memory route: lost is at least twice won | 0.45 |
| P5 | Authors 5 and 6: exactly four of eight rules have a gain above 0, and exactly one a gain of at least 0.15 | 0.85 |

Reasoning for P2 and P3. If the two tools' errors on those positions were independent, about 250 positions
would have both right, 710 lost and 530 won. They are not independent: both tools read the same sequence and
easy positions are easy for both. I expect roughly 450 to 500 both right, about 480 lost and about 300 won.

## What each outcome would mean

- P2 holds: section 12's "most a perfect repair could return" understates by a factor of two or more, and the
  sentence is withdrawn in favour of: net deficit 184; gross loss as counted; achievable benefit unmeasured.
- P2 fails (lost under 368): the net is close to the gross loss, and the original sentence was nearly right
  for a position-wise repair, though still not a bound once the repair changes the tool's state.
- Either way a replay, not a count, is what measures a repair.
