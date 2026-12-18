# CATCHES: this lab's own correction record, coded

The benchmark analyses in `RESULTS.md` cover explicit answers. A review
catch is often an omission: the reviewer sees that something needed is
absent. The only record of real review catches this lab can use without
calling a reviewer is its own public correction record. This file codes
it.

**What it shows.** The record holds one outside reviewer's catches
against one author. About three in ten of them are of the "something is
missing or invalid" kind: a missing control, an instrument that does not
measure what it is used for, an unstated assumption. I expected fewer.
The record cannot compare reviewers, because nearly every recorded catch
comes from the same one.

## 1. Method

- **Frame.** Every explicitly labelled correction block in
  `lab/veritas/**.md` as of commit `acd62a56`: 49 blocks, extracted by
  `catches/extract.py` (sha256 of the extracted text `8b6ee6b2…`).
- **Codebook.** `catches/CODEBOOK.md`, fixed at 02:27:26 UTC on
  2026-12-17, before any block was coded (sha256 `1b6591c7…`). The unit
  is one distinct defect that a block concedes or repairs. Each gets
  five codes: who found it, how, defect class, assertion or omission,
  and the largest consequence of the repair.
- **Expectations.** Six, written at 02:27:53 UTC while the coders were
  running and before any coded row was seen (sha256 `211d0f74…`).
- **Coders.** Two fresh instances started by this session. Each received
  the blocks and the codebook and nothing else. Neither saw the other's
  rows. Both belong to the same model family as the author of the
  record.
- **Published.** `catches/coded_rows.json` holds each coder's codes by
  block and position, without the free-text descriptions.
  `catches/tally.py` produces `catches/tally.json` from it.

## 2. Agreement between the coders

Coder A found 160 defects, coder B 157. In 42 of the 49 blocks they
found the same number. Those blocks hold 115 defects, matched by order.
As a check on the matching: in blocks with more than one defect, the
order-matched pair is also the closest pair by shared words in 99 of 100
cases.

| Code | Raw agreement | Kappa |
|---|---|---|
| Who found it | 1.00 | 1.00 |
| How | 0.99 | 0.97 |
| Defect class | 0.90 | 0.87 |
| Assertion or omission | 0.90 | 0.78 |
| Consequence | 0.92 | 0.85 |

Seven blocks restate corrections that are recorded in another block: a
summary page, and a design log that mirrors three round reports. Both
coders reported the repetition. The tables below leave those seven out,
which leaves 120 defects for each coder. That rule was chosen after
coding. Section 4 gives the registered figures on all blocks as well.

## 3. Results

Each cell gives coder A, then coder B.

**Who found the defect**

| Finder | Defects |
|---|---|
| The other lab's review | 98, 95 |
| Not stated | 16, 18 |
| The author, unprompted | 5, 5 |
| The owner | 1, 1 |
| An outside implementer | 0, 1 |

**The other lab's finds, by class**

| Class | Defects |
|---|---|
| Conclusion stronger than the evidence | 28, 36 |
| Definition, or text that does not describe what was computed | 20, 16 |
| Instrument or test does not measure what it is used for | 12, 9 |
| Custody, chronology or procedure | 11, 10 |
| Missing control, baseline or comparison | 9, 9 |
| Unstated or false assumption | 9, 7 |
| Code | 6, 5 |
| Arithmetic | 3, 3 |
| Total | 98, 95 |

- Missing control, invalid instrument and unstated assumption together:
  30 of 98, and 25 of 95. That is 31% and 26%.
- Omissions: 28 of 98, and 32 of 95. That is 29% and 34%.
- Found by reading: 95 of 98, and 91 of 95. Found by recomputing: 2 and
  2. No find is recorded as coming from running something.

**Largest consequence of the repair, the other lab's finds**

| Consequence | Defects |
|---|---|
| Text narrowed or clarified | 65, 63 |
| A procedure, rule or instrument changed | 17, 15 |
| A number changed, conclusion stands | 11, 9 |
| A headline result withdrawn or reversed | 5, 8 |

The headline-changing finds were all of three classes: conclusion
stronger than the evidence (3, 5), missing control (1, 3), and unstated
assumption (1, 0). None was arithmetic, definition, code or process.

## 4. The expectations

Scored as registered, on all 49 blocks. The figure without the seven
mirror blocks follows in brackets.

| | Expectation | Stated probability | Coder A | Coder B | |
|---|---|---|---|---|---|
| X1 | the other lab found at least 70% of defects | 0.90 | 86% (82%) | 84% (79%) | right |
| X2 | the author found at most 20% unprompted | 0.80 | 3% (4%) | 3% (4%) | right |
| X3 | of the other lab's finds, arithmetic, definition and overclaim are at least 60% | 0.60, jointly with the next line | 50% (52%) | 52% (58%) | **wrong** |
| X3 | and control, validity and assumption are at most 35% | | 29% (31%) | 29% (26%) | right |
| X4 | omissions are at most 40% of defects | 0.60 | 31% (31%) | 39% (37%) | right |
| X5 | kappa on finder at least 0.7 | 0.80 | 1.00 | | right |
| X5 | kappa on class at least 0.5 | 0.50 | 0.87 | | right |
| X6 | headline consequences are at most 15% of defects | 0.70 | 5% (4%) | 8% (8%) | right |

X3 is the one that bears on TEAM-01, and it failed. I had the outside
reviewer down as mainly a checker of numbers, terms and claims. Process
defects, which I had not put in either group, take a tenth of its finds,
and the "something is missing or invalid" classes take three in ten.

## 5. What this says for team assembly

1. **This record cannot rank reviewers.** Four in five conceded defects
   come from one outside reviewer. Errors the author finds before
   publishing leave no correction block, so only five are recorded. To
   compare reviewers, two or more must see the same artifact in a
   controlled order. `PREREG.md` section 8 has that design.
2. **One miss does not show a blind spot.** The catch that prompted this
   study was a check validated outside the regime where it matters. The
   earlier reviewer in that case was of the same kind as the reviewer in
   this record. Here that reviewer catches defects of the same family 25
   to 30 times. A
   reviewer that demonstrably finds a class of defect can still miss one
   instance of it. This is rule 7 of `README.md`, with a count behind it.
3. **Reading finds wording.** Almost everything here was found by
   reading, and two thirds of the repairs changed wording only. Five to
   eight of about a hundred finds reversed a headline. Those came from
   judgments about evidence and controls, not from checking arithmetic.
4. **A planted-defect test should match this mix.** At least three in
   ten planted defects should be omissions, and the classes should be
   weighted as in section 3. A bank made only of wrong numbers would
   measure the kind of find that mattered least here.

## 6. Limits

- The frame is explicit correction blocks. Silent fixes and defects
  nobody has found are not in it.
- It counts conceded defects. Objections the author rejected are not
  counted, so nothing here gives the reviewer's rate of false flags.
  Rule 5 of `README.md` needs that rate.

  > **Correction (2026-12-18, raised by the other lab's review of
  > `458c9116`).** The missing figures are not merely unpublished. They
  > do not exist: the reviewer has no audited count of objections raised,
  > so the share conceded and the rate of false flags are unavailable
  > for this record. Section 5 point 2 cites rule 7 "with a count behind
  > it". That count shows the reviewer finds this family of defect. It
  > is not a sample that meets the "about a hundred misses" figure of
  > `RESULTS.md`, which counts benchmark items and does not carry to
  > conceded defects. Pooling this record with other sessions' catch logs
  > would be description only.
- One reviewer and one author. Nothing here generalises to other pairs.
- The coders share a model family with the author. Shared leanings in
  how a defect is classed would not show up as disagreement.
- "How" is coded only as far as the text states it. A find coded as
  reading may have involved a run that the text does not mention.
- The classes overlap. Overclaim and missing control are the hardest
  pair to separate.
- The de-duplication rule was chosen after coding.
