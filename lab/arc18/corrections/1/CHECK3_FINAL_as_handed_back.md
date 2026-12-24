# Last check of ARC-18 before the freeze: the changed text against the files in `final/`

`B` is this audit folder. Scripts are in `B/work/` (names starting `fin_`), their output in `B/work/out/`.
Every script was run as `OPENBLAS_NUM_THREADS=1 python3 -s -B` (or `bash`), one at a time.

**Result: no A, two B, six C.** The comparison of the two rehearsals (item 2) and the hashes and the
probability table (item 3) hold in full. Nothing was refitted: see "Not checked".

Finding 2 is a remainder of the addendum's finding 2 that I did not see when I wrote the addendum: the code
it concerns was already in the files I reviewed then.

## Findings

| # | grade | file and line | the statement | what the files show |
|---|---|---|---|---|
| 1 | B | `PREREG.md` 168 (section 2, "What a third check changed") and 529 (section 8) | "the one where the learner leads"; "the one panel where the learner leads" | The learner is ahead of GAMM on two of the four three-input panels, Produc (+0.29) and Gasoline (+0.07), and Gasoline was in the 7-knot check. Line 231 and `dev/README.md` 67 say it rightly: "the one that carries the learner's lead" |
| 2 | B | `real18.py` 286-292 with `pool18.py` 48 (`kept`); the text at `PREREG.md` 187 and 598 | "a result file that records any failure is not read"; "written whole and without a recorded failure is read" | One failure is not recorded as a failure. When the classical chooser's refit of a form without the ends fails, the guard passes over it: the form is left out of the choice and the file shows only a missing entry in CV's `ends`. Such a file is read on a restart. A machine short of memory at that moment would leave a whole file with another CV figure than an unbroken run's, and CV enters B3, B11 and the main figure |
| 3 | C | `PREREG.md` 227 | "the cap is not the cause (above)" | The evidence comes after it, in the fits bullet (lines 248-249). Nothing above line 227 speaks of GAMM's cap. It should read "(below)" |
| 4 | C | `PREREG.md` 187 ("a result file that records any failure is not read"); 598 has "without a recorded failure" | "any failure" | `pool18.kept` refuses a file with a lost cell or a form without an error figure. A file that records a candidate kind left out after a failed fit (`info.failed`) is read. The behaviour is right; the word "any" says more than the code does. "a failed form or a lost cell" would be exact |
| 5 | C | `dev/README.md` 68; `dev/check3/ANSWERS.md` 18 | "on seventeen lines"; "Tested on seventeen lines" | `pool_lines_out.txt` holds 26 lines, each alone (`ANSWERS.md` 52 says 26) |
| 6 | C | `PREREG.md` 565-566 (section 8); `dev/README.md` 34 | "took another argument in one cell ..., and its error rose by 0.07 to 0.08 in log" | 0.07 to 0.08 is the change of the panel's row, the mean of three spread cells. Read as it stands, it is the cell's rise, which would be about three times that |
| 7 | C | `dev/README.md` 46-47 and 70 | "equal but for the seconds recorded; so are the record of each part ..." | The record of each part holds no seconds. It differs by the mark of the datasets read (33 and 2 rows), which `rehearsal_compare.py` leaves out by design and says so in its output |
| 8 | C | `dev/check3/work/out_final/`, `dev/checks/resume_out.txt` 19 | three small things in filed outputs | (a) `add_sh_other_pool_files.txt` cannot be made with the filed `add_sh_test.sh`, and the changed script is not filed. (b) Both `add_sh*.txt` begin "run18.sh is the file of after/arc18, byte for byte" while they show the frozen script. (c) `resume_out.txt` calls "the last rehearsal" what is now the fourth |

### Witnesses

**1.** `python3 -s -B work/fin_check.py $B` (from the result files of `final/reh_last/multi`):

```
subjects: [10, 46, 51, 48, 18] | by panel against GAMM: ['-0.04', '-0.10', '-0.05', '+0.29', '+0.07'] | mean +0.035; panels ahead 2
```

`sed -n 93,97p final/reh_last/analysis18.txt`, column GAMM: Grunfeld -0.04, Cigar -0.10, Guns -0.05,
Produc +0.29, Gasoline +0.07; line 145: `B1 ... +0.035 [-0.066, +0.169] 2:3 of 5`.
`cut -c1-20 final/arc18/dev/checks/knots7_out.txt`: the nine cells are gasoline, guns and cigar.
Why B and not A: it is false as written, and it stands in the bullet that corrects a false statement about
these same panels. No figure or verdict rests on it, and it understates the learner. Line 224 ("behind on
three panels of five") is right.

**2.** `sed -n 286,292p final/arc18/real18.py` ends:

```
            except Exception:  # a form that cannot be refitted without the ends cannot be chosen
                pass
```

`python3 -s -B work/fin_ends.py $B` (output `work/out/fin_ends.txt`):

```
part multi: cells with a CV record 20, without 0; shapes of its 'ends' entry ['dict:5']; cells where a classical form has a figure and no entry in 'ends': 0
part one: cells with a CV record 132, without 0; shapes of its 'ends' entry ['dict:7']
Grunfeld's file of the last rehearsal as it is: read
the same file as it would be written had the refit of OWN without the ends failed in one cell (the chooser then picks WITHIN: error 0.6454 becomes 0.7341): read
```

The second file is made by hand from the first, as the code would write it; I did not make a fit fail. In
the rehearsal no cell lacks an entry, so no rehearsal figure is touched. The same guard swallows the failure
in a run without any stop; a restart only keeps what it left. Two ways to close it:

- In the text alone: say in section 9 that a failed refit inside the chooser is not recorded as a failure,
  and that after the run the cells whose `ends` holds fewer than 5 forms (part B) or 7 (part A) are counted
  and reported. 5 and 7 are what every cell of the rehearsal holds. That can be read from the result files
  and needs no change to frozen code. A missing entry does not prove a machine failure: a refit whose error
  is not a number is left out the same way.
- In `kept`: also refuse a file in which a cell's `ends` lacks a classical form that has a figure. No file
  of the last rehearsal would be refused, but `pool18.py` and its hash would change.

Why B and not A: it needs a machine that fails at that one step and then goes on, the same condition as the
addendum's finding 2, which I graded B.

**3.** `grep -n "cap\b\|caps\b" final/arc18/PREREG.md`, lines below 250: 103 (the random-coefficient rival),
227 (this sentence), 244-249 (the fits bullet, with "0.1208 against 0.1203").

**4.** `python3 -s -B work/fin_text.py $B`, part 1 (`pool18.kept` as frozen, on records made by hand):

```
whole, no failure: read
a lost cell (cells_failed): not read (fitted again)
a form with an error and no figure: not read (fitted again)
a form with no figure: not read (fitted again)
not eligible, no cells: read
a cell dropped by rule (part one's cells_dropped): read
a candidate kind left out after a failed fit (info.failed), the form itself ran: read
cells that are not records: not read (fitted again)
```

A kind is left out only after a `LinAlgError` or `ArithmeticError`, which is the code's own and comes back
the same. A `MemoryError` is not caught there and fails the whole form (`out_final/add_resume.txt`, scenario
s9). So this is wording, not a fault.

**5.** `grep -c "" final/arc18/dev/checks/pool_lines_out.txt` prints 40: one heading, 26 lines each alone, one
heading, 12 candidates.

**6.** `grep -n "plm/Cigar" final/arc18/dev/rehearsal_two_starts/analysis18.txt final/arc18/dev/rehearsal/analysis18.txt`:

```
two starts: 46  8  +1.46  +0.23  +0.61  +0.00 ...  f(log(x2*x3)) | f(log(x1/x2)) | f(log(x1*x3))
last:       46  8  +1.38  +0.15  +0.53  -0.07 ...  f(log(x2*x3)) | f(log(x1*x3)) | f(log(x1*x3))
```

One cell, the second, changed its argument. Against OWN, WITHIN, RC and ADD the row fell by 0.08, 0.08, 0.08
and 0.07. If the other two cells did not move, that cell's own rise is 0.21 to 0.24. I could not read it
directly: the per-cell results of the two-starts rehearsal are not in my folder. Section 2 (lines 219-221,
"it went from +1.46 to +1.38") is fine as it stands.

**7.** `fin_check.py`, part 1:

```
part one, pool.json: differing entries {('read_from_a_stopped_run', 'key on one side'): 33}; rows 36, in 33, marked read 33
part multi, pool.json: differing entries {('read_from_a_stopped_run', 'key on one side'): 2}; rows 5, in 5, marked read 2
```

**8.** `cmp work/add_sh_test.sh final/arc18/dev/check3/work/add_sh_test.sh`: equal. That script gives the four
pool files the same content, and `out_final/add_sh.txt`, test 5, still ends `DONE (exit 0)`.
`head -n 1 out_final/add_sh.txt out_final/add_sh_other_pool_files.txt`: both "run18.sh is the file of
after/arc18, byte for byte". The claim itself holds on the frozen file: see `fin_sh.txt` below.

## What I checked and found true

### 1. The statements the two diffs add or change

**`run18.sh`** (`bash work/fin_sh_test.sh $B`, the frozen file byte for byte, stand-ins for the three
programs; output `work/out/fin_sh.txt`):

- `run_id.txt` has four lines. Line 2 is the SHA-256 of the first pool file, line 4 that of the data
  folder's path.
- A resume with the same command ends `DONE`, and each of the four step logs gains one "start again" line.
- A resume is refused, with "this output folder was not started with this freeze list, these pool files and
  this data folder" and exit 2, in each of these: another first pool file; another data folder; an output
  folder never started; `run_id.txt` taken away; a line added to `FREEZE.sha256`.
- A pool file of another name and the same content resumes. That agrees with the text: the files are known
  by content.
- When the planted check fails, the run prints `PLANTED-FAIL`, exits 1, and the data folder holds no file.

**`pool18.kept` and failure records:** witness 4 above, with the gap of finding 2. `work/fin_resume.py` (my addendum's scenarios on the
frozen code): a stopped pool taken up again gives a record equal to the unbroken run's but for the mark and
result files equal byte for byte; a file put under a candidate's name by hand is read and carries the mark,
as `ANSWERS.md` says; the file recording a memory failure is not read, and the candidate fitted again has
the unbroken run's figure (0.84636).

**`build_pool18.py` marks** (`fin_text.py`, part 2, 57 lines, the frozen file beside the one of `after/`):
13 lines come out differently, all of them at marks or dashes. Marks around each name of a + list are taken
off; curly quotation marks and the two long dashes are known; a line with a mark inside a field (`It's`,
``In`side``, `a*b+c`) is passed over and printed. Section 4.1 as changed agrees with this and with
`pool_lines_out.txt`, including "the same item named under another package is another candidate" and the
printing of lines with four or more commas, a plus sign or a vertical bar.

**`analyse18.py`:** the only changes since the file I reviewed are the two "the control's evidence kept"
lines and the count of datasets read (`work/fin_code_diff.txt`). The counting of the control by its choice
is the code I tested in the addendum. Section 5's new bullet and the labels of B8 and B16 agree with it.

**`real18.py`:** line 53 `MAXSUBJ = 100`; lines 86-87 draw with seed 18 after the conditions.
`out_final/add_maxsubj.txt` is equal to mine, line for line.

**Section 2.** From `fin_check.py` and `work/fin_counts.py`, on the result files of `final/reh_last`:

- +0.035 with three panels behind; Produc +0.29, its three spread cells +0.154, +0.673, +0.051; without the
  capped cell -0.003. One GAMM fit of 20 at its cap, and it is that cell (Produc, spread 2).
- No kind left out after a failed fit, no form failed, no cell lost, in either part.
- No final fit of T18, T18f, T18s, T18a, T18d0, T18n or T18fn at its cap; one of T18l (Produc, spread 3,
  where T18 took f(x2)).
- 20 kept cross-fits at the cap, all four cells on Produc (48 subjects), margin 7.38, evidence of the kind
  taken 86.9 to 112.0. 1,040 candidates' cross-fits and, as counted in CHECK3, 80 lines make 1,120. The
  line moved in 2 folds.
- `cap_out.txt`: at 1,600 the same kind and the same error to four decimals in the four cells; 2, 0, 1, 0
  kept cross-fits still at the cap, three in all.
- Run time, `final/reh_fourth/run_log.txt`: 01:49:33 to 02:28:37, 39 minutes; 315 s, 567 s and 1,462 s are
  5, 9 and 24 minutes.
- "twelve things to correct", and the three that take something away, match CHECK3's findings 12(a), 7 and
  3. "seven things ..., two of them of weight" matches the addendum (two B, five C).
- `knots7_produc_out.txt`: -0.002, -0.020, +0.054, mean +0.011, 7 worse in two of three cells. Nine of
  twelve cells and 0.036 follow from that and from `knots7_out.txt`.
- The other figures of these passages are those of `analysis18.json`, which is byte-identical to the one I
  checked in CHECK3 (`cmp rehearsal_out/analysis18.json final/reh_last/analysis18.json`).

**Section 8's new limits:** 33.351 is the largest GAMM error in a first-window cell (Cigar).
`gammeq_out.txt`: errors differ by 0.00008, 0.00003 and 0.0009, and in the third another start was kept.
80 control cells at 95% allow four departures. The panels have 10, 46, 51, 48 and 18 subjects.

**Section 9, item 3:** each sentence agrees with the tests above, but for finding 2. The planted check's closest condition:
on the world `additive3` GAMM 0.131076 and T18 0.106578 differ by 0.0245 against the 0.03 allowed, so it
passes by 0.0055.

**`dev/README.md`, the new sections:**

- `dev/rehearsal/` is `final/reh_last` byte for byte in the nine files they share; `rehearsal_before_restart/`
  is the fourth's analysis and run log byte for byte. The pool files have 36 and 5 rows, and lines 2 and 3
  of `run_id.txt` are their SHA-256.
- The start is at 03:48:53 UTC on 24 December 2026.
- `resume_out.txt`: 0.153 s against 1 m 29.8 s; the cut file made again is equal but for the seconds.

**`ANSWERS.md`, the addendum part:** rows 1 to 7 each agree with the frozen code (tests above; `os.fsync`
at `pool18.py` 114-115; 26 "T18n chose line  T18fn chose line" entries and no "T18n took" in the last
`multi_log.txt`). `CHECK3.md`, `CHECK3_ADDENDUM.md`, `BRIEF.md`, my six `add_` scripts and the listing of
changes (five files) are byte-equal to mine.

"They differ where the fixes are and nowhere else" holds for what the scripts print:

| output | lines that differ from mine | what they are |
|---|---|---|
| `add_maxsubj.txt` | 0 | |
| `add_pool.txt` | 31 | the lines with marks and dashes |
| `add_marks.txt` | 12 | the new wording and the count lines |
| `add_analyse.txt` | 18 | the new wording and the count lines, and six lines my script found by the old wording |
| `add_resume.txt` | 18 | scenario s9; the shell's `time` lines; a block of log lines that the script does not print (I had appended it to my file with a separate command) |
| `add_sh.txt` | 17 | the "start again" lines; the refusal for folders that do not exist; one "1 s" against "0 s" |

### 2. `rehearsal_compare.py`, run by me

`python3 -s -B final/arc18/dev/checks/rehearsal_compare.py final/reh_fourth final/reh_last > work/out/fin_compare.txt`,
then `cmp` with `rehearsal_compare_out.txt`: **equal byte for byte.**

I confirmed its claims with a comparison of my own (`fin_check.py`, part 1), which lists every differing
entry by the name of its key:

- 33 and 5 result files with the same names. The only differing entries are `sec` (284 and 187 of them).
- `planted.json` differs in `seconds` alone.
- `analysis18.json` is identical, bytes included.
- `analysis18.txt`, 162 lines each, 16 differ: two PART lines with the count read (33 and 2), two lines with
  "the control's evidence kept", and twelve expectations (B1 to B6, B8, B11, B13, B15, B16, B17) whose
  probability or label changed.
- 33 of 36 rows and 2 of 5 are marked.
- `run_log.txt` shows three starts: 03:48:53, stopped after the planted check and inside part one;
  03:56:03, part one 486 s, stopped inside the several-input part; 04:17:18, part one 1 s, several-input
  part 1,713 s, end 04:51:00.
- 8 of 33 and 2 of 5, as far as the logs show: in `one_log.txt` the second start prints 8 lines "read from
  a stopped run" and the third 33; in `multi_log.txt` the third start reads Grunfeld and Gasoline and fits
  the other three.

### 3. Hashes and probabilities

- `sha256sum` of the eight code files in `final/arc18` equals `dev/rehearsal/code_sha256.txt` line for line.
- `fin_text.py`, part 3: `rows in the tables 27, entries of PROB 27; equal: True; sums 7.35 and 8.47`, and
  the text says the same two sums.

### 4. Sentences left over

A search of the final `PREREG.md` and `dev/README.md` for the old wordings (300 subjects in part B, "kept
the line", "hardly moved", "curves only", "the three panels", "31", empty folders, "T18n took") found
nothing beyond findings 3 and 5 and the dated line of finding 8(c). Line 323 ("at most 300 subjects") is
part A's frozen harness and is right. The header of `run18.sh` agrees with its code.

## Seen in passing, not graded

- "each log has a line where a start begins" (`dev/README.md` 43) is true of the two starts with `resume`.
  The first start has no line; `multi_log.txt` begins with the second start's line because the first never
  reached that part.
- In the last rehearsal the several-input part took 1,713 s for three panels, against 1,462 s for all five
  in the fourth. The text takes its times from the fourth and says so. I do not know what else the machine
  was doing then, so I draw nothing from it beyond this: 39 minutes may be on the low side.
- `plm,Half,id,year,a+,y` becomes a candidate whose list has an empty name. This is the same as before the
  change. I did not follow it into `pool18.py`.

## Not checked

- **Nothing was refitted.** Figures were recomputed from the result files of `final/reh_last`, or taken
  from `analysis18.json`, which is the file I checked in CHECK3. 0.562, 0.413, 0.928, 0.505, +0.26, +9.52,
  +9.57, the null-fleet counts of the second audit and "about three times as long" rest on CHECK3.
- `FREEZE.sha256` is not in `final/arc18`, so "the same hashes as in `../FREEZE.sha256`" (`dev/README.md`
  39) could not be checked. The `@@WRITTEN@@` placeholder is as you said.
- That the last rehearsal was run by those eight files, on the machine of the registered run and on four
  processes: I have only its own freeze check (every line OK) and the hash list.
- The stops themselves. I have the logs and the files left afterwards, not the moments. A stop by the
  machine (power, memory) and another machine or other libraries are untried, as the text says.
- The real fetch (`curl`, `os.fsync`, the rename) was read, not run: no network.
- `fleet18.py`, `one18.py`, `planted18.py` and `excluded.json` are byte-identical to the files I reviewed
  for the addendum and were not read again. Statements the diffs did not touch were not reread, apart from
  the search of item 4.

## Left behind

`work/fin_*.py` (five scripts), `work/fin_sh_test.sh`, `work/fin_code/` (a copy of the frozen code for my tests),
`work/fin_code_diff.txt`, `work/fin_sha_before.txt`, `work/fin_sha_now.txt`, and `work/out/fin_*.txt`.
`final/arc18` is unchanged: 208 files, the same names and hashes before and after. No `__pycache__`
folder, no temporary folder and no running program remain.
