# ARC-17 post-hoc 2: where the tool's large misses are

Post-hoc. Written at 2026-12-23 20:28 UTC, after the registered outcome, after `RESULTS.md` (`991908e5`) and before
`misses17.py` was run on anything. Append-only from here.

## Why

The audit of the results text found that on two unregistered measures of typical error the tool is nearly
level with SMOOTH, while on the registered root mean square error it is 1.33 times worse (`RESULTS.md`
section 2). So the registered gap is made by larger misses on a minority of held-out points. `RESULTS.md`
section 14 says that finding where those misses are comes before any repair. This is that step, as far as the
stored outputs allow.

The tool's prediction for a subject has two parts: its per-system model (ALONE is that model with nothing
learned from the fleet) and, where one was adopted, a term learned from the fleet. A large miss can be
inherited from the first part, which the term then failed to repair, or made by the second. The two call for
different repairs: pooling the per-system part's own coefficients across the fleet, or restraining the term
outside the range the windows cover.

## What it reads

Only the committed outputs of the registered run. Each result file stores every subject's own root mean square
error for every form in every cell. Per-observation errors are not stored, so this cannot say how far from a
window the misses are; that needs a rerun with the harness instrumented and is not done here. Definitions are
in the docstring of `misses17.py`; a large miss of A against B is an error more than twice B's and more than
0.25 above it.

## What I have seen that bears on it

`results/summary17b.txt`: the two other error measures (section 3); the tool's error is lower than SMOOTH's in
3,121 of 8,238 subject-cells (section 13); in 13 of the 57 spread cells with a term the tool is worse than
ALONE (section 7). I have not counted large misses, trimmed anything, or compared the tool's per-subject errors
with ALONE's subject by subject.

## Expectations

| | Statement | p |
|---|---|---|
| M1 | Over all subject-cells of the spread cells, the tool's large misses against SMOOTH are under 20 per cent of them, and more numerous than SMOOTH's large misses against the tool | 0.70 |
| M2 | With the top tenth left out in each cell (subjects ranked by the larger of the two errors), the tool's figure against SMOOTH rebuilt from per-subject errors is less negative than half of the same figure with every subject in | 0.55 |
| M3 | In the spread cells where the tool adopted a term, at least 60 per cent of the tool's large misses against SMOOTH are subject-cells where ALONE has a large miss against SMOOTH too | 0.55 |
| M4 | In those large misses the median of the tool's error over ALONE's lies between 0.8 and 1.25 | 0.60 |
| M5 | The tool's worst tenth of subject-cells carries a larger share of its summed squared error than SMOOTH's worst tenth carries of SMOOTH's (mean over datasets of the two shares) | 0.65 |

Sum of the probabilities: 3.05 of 5.

## What each outcome will be taken to mean

- M3 and M4 hold: the tool's large misses are mostly the per-system model's own, left standing by the term.
  The repair to try first is to pool the per-system part's coefficients across the fleet, which is what SMOOTH
  does with level and slope.
- M3 fails and the ratio in M4 is mostly above 1.25: the adopted term makes misses of its own. The repair to
  try first is on the term: hold it flat beyond the range the windows cover, or draw its coefficient harder
  towards the fleet's mean.
- M2 fails: a tenth of the subjects does not carry the gap, and "large misses on a minority" is too simple a
  description of it.
- Whatever comes out, this is a reading of 33 datasets whose results I have seen. It can point a repair; it
  cannot test one. A repair is tested on datasets not yet chosen.

---

## Outcome (appended 2026-12-23 20:28 UTC; `report.txt`, from `misses17.py` as committed at `89f11abc`)

99 spread cells, 8,256 subject-cells. Rebuilt from per-subject errors with subjects weighed equally, the tool's
figure against SMOOTH is -0.281 (registered, over every held-out point: -0.283), so the per-subject record
carries the registered gap.

| | Statement | p | Outcome |
|---|---|---|---|
| M1 | The tool's large misses against SMOOTH are under 20 per cent of subject-cells and more numerous than SMOOTH's against the tool | 0.70 | **holds**: 1,175 (14.2%) against 463 (5.6%) |
| M2 | With the top tenth left out, the figure against SMOOTH is less negative than half of the full one | 0.55 | **holds**, narrowly: -0.128 against half of -0.281, which is -0.141 |
| M3 | In cells with a term, at least 60 per cent of the tool's large misses are ALONE's large misses too | 0.55 | **holds**, at the edge: 576 of 940, 61 per cent |
| M4 | In those large misses the median of the tool's error over ALONE's is between 0.8 and 1.25 | 0.60 | **holds**, at the edge: 1.22 |
| M5 | The tool's worst tenth carries more of its squared error than SMOOTH's worst tenth of SMOOTH's | 0.65 | **holds**: 0.562 against 0.486 |

Five of five hold; the probabilities summed to 3.05. Three of the five held narrowly, and the reading I wrote
down for "M3 and M4 hold" is stronger than what the report shows. What it shows:

- **The gap is concentrated, as the audit's reading said.** A tenth of the subjects carries about half of it
  (-0.281 to -0.128), a quarter carries four fifths (-0.051). Against MEAN the gap is gone with a tenth left
  out (-0.146 to -0.013) and reversed with a quarter left out (+0.080). The median over subjects of the log
  ratio is -0.068 against SMOOTH and +0.119 against MEAN.
- **The large misses have both sources, and neither is small.** In the cells where the tool adopted a term,
  ALONE has 2,123 large misses against SMOOTH (2,358 in all cells, less the 235 in cells with no term, where
  the tool is ALONE). The tool has 940. Of ALONE's 2,123 the term removed 1,547, about three quarters, and
  left 576. It added 364 where ALONE had none. So of the tool's 940 large misses 61 per cent are inherited
  and 39 per cent are the term's own.
- **Where a large miss stands, the term more often made it worse than better.** In the 940, the tool's error
  is more than 1.25 times ALONE's in 449, within 0.8 to 1.25 of it in 335 and below 0.8 of it in 156. The
  median of 1.22 sits just inside the band I registered; nearly half of the cases sit above it.
- **Large misses are more frequent where a term was adopted**: 18.2 per cent of subject-cells in cells with a
  term, 7.6 per cent in cells without. Cells without a term are mostly fleets where SMOOTH gains less over
  each subject alone, so this is not a clean comparison, and I draw nothing from it beyond the count.
- By dataset the picture is uneven. The tool's large misses exceed a fifth of subject-cells in 9 datasets
  (`nlme/Remifentanil` 56 per cent, `ggplot2/txhousing` 37, `AER/Guns` 36, `plm/Cigar` 33). SMOOTH's exceed
  a fifth in 3 (`fishdata/adult_growth` 54 per cent, `survival/pbcseq` 26, `plm/Grunfeld` 23). On
  `tidyr/population`, the dataset furthest behind (-1.84), almost no subject-cell is a large miss by this
  definition (0.6 per cent): there both errors are small and SMOOTH's is uniformly smaller, which this
  definition does not catch.

**What I take from it.** Not "pool the per-system part first", which is what I wrote for this outcome, but
both repairs: the per-system part's own misses are the larger group (61 per cent), and the term's own are too
many to leave (39 per cent, and a worsening in nearly half). A repaired tool should pool the per-system
part's coefficients across the fleet and should restrain the term where it predicts outside the range it was
learned on. Which of the two buys more can only be measured by building both, and on datasets not yet chosen.

**Limits.** Subjects are weighed equally here and observations in the registered error; the two agree to
0.002 on the figure against SMOOTH. The definition of a large miss is mine and was fixed before the run; a
different factor or floor would move every count. Per-observation errors are not stored, so nothing here says
how far from a window the misses are. All 33 datasets had been seen.
