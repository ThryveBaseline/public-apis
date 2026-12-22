# ARC-13 post-hoc 1: what the consulted tables hold, and why one single-law rule was half learned

Written and committed before `posthoc1.py` is run on the registered stream. Nothing here was registered in
`../PREREG.md`. The script was debugged only on the development rehearsal (made-up rules, development seed).
Append-only after this commit.

## Why

On the new blind stream the tables learned one single-law rule well (abs_gap, 0.827 in the last quarter) and the
other poorly (nim_sum, 0.408, oracle 0.906). `../RESULTS.md` section 8 gives a reading: tables that mix problems
from different laws crowd the consulted tables and slow the single-law rules. That reading was made after the run
and not tested.

## What is run

The frozen tool, unchanged, on the registered new-blind stream (same seed, no new seed spent).

- **A.** From the stored predictions: for each rule, the share of positions with tables in charge in the last
  quarter, and the tool's accuracy there and elsewhere.
- **B.** A replay with the tables watched: which table every filed sequence went to. For each table consulted at
  the end: its members by rule and by law, and how many of its cells equal the commonest law's.
- **C.** The tool on the same stream with kinds removed, sequences kept in order. REACH keeps the grammar's two
  kinds and the four rules within reach. REACH-minus-abs_gap and REACH-minus-nim_sum drop one more. CAP160 is the
  whole stream with the cap on consulted tables raised from 40 to 160.

## Expectations (p = this lab's prior)

| | expectation | p |
|---|---|---:|
| E1 | The replay reproduces the stored predictions (largest difference at most 1e-6) and the same tables-in-charge flags. If not, nothing below is evidence. | 0.95 |
| E2 | The largest table consulted at the end is at least 85% abs_gap sequences, and the second largest at least 85% nim_sum. | 0.50 |
| E3 | Of the other consulted tables, at least 60% are mixtures: their commonest law holds under 75% of the members. | 0.65 |
| E4 | Last quarter, positions with tables in charge: on nim_sum sequences the tool is right less than 0.60 of the time; on abs_gap at least 0.85. | 0.50 |
| E5 | **Crowding by the rules out of reach is the cause.** On REACH, nim_sum reaches at least 0.70 in the last quarter (0.408 in the registered stream). | 0.40 |
| E6 | On REACH, abs_gap is at least 0.78 in the last quarter. | 0.75 |
| E7 | **The two single-law rules get in each other's way.** Dropping abs_gap from REACH raises nim_sum's last quarter by at least 0.10. | 0.50 |
| E9 | **Alone it is learned.** On REACH-minus-abs_gap, nim_sum reaches at least 0.70 in the last quarter. | 0.65 |
| E8 | The cap is not the cause: CAP160 changes nim_sum's last quarter by less than 0.05 and the whole stream's by less than 0.01. | 0.60 |

E4 is a coin flip between two pictures: the wrong table is in charge on nim_sum problems, or the right table is
in charge too seldom. E4 holding means the first.

## What each outcome would mean

- E5 holds: the rules out of reach slow the learning of those within reach, and section 8's reading stands. The
  price of unlearnable kinds is then larger than "no gain on them".
- E5 fails and E7 holds: the two single-law rules are confused with each other. Counted from the two rules
  alone while this file was written, with nothing run: nim_sum equals abs_gap on 31 of 49 cells. A problem shows
  about three transitions, so about a quarter of nim_sum problems agree with abs_gap's table on everything they
  show, and a problem that agrees with two tables joins the larger. That count lowered this lab's prior for E2
  and E5 and is now its leading guess. Section 8 then gets a correction block.
- E9 fails: nim_sum is hard even alone. The candidate named beforehand: nim_sum equals the law x + u on 25 of 49
  cells, so some of its problems never leave the grammar and are never filed.
- E5, E7 and E9 are not exclusive, and E5 holding leaves little room for E7.
- E3 failing: the small consulted tables are mostly single laws of the six-law families, and the tables are
  closer to learning those families than section 8 says.
- E8 failing: a constant set by judgement decided part of the result.

## Limits

One stream and one seed. Removing kinds shortens the stream and changes what memory holds, though each law's
sightings are unchanged. The expectations were written by the lab that made the reading under test, after
seeing the registered results.
