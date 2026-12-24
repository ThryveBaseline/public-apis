# Addendum to the third check: the code changed after my copy was taken

Scope: `after/changes_after_check3.diff` and `after/arc18/`, questions A to E. The text as it now stands
(`PREREG.md`, `dev/README.md`) is not in `after/` and was not checked.

Witness scripts are `work/add_*`, run from this folder (`$B`) as `OPENBLAS_NUM_THREADS=1 python3 -s -B work/<script> $B`
(`work/add_sh_test.sh` with `bash`); what each printed is in `work/out/add_*.txt`. They load `work/add_code/arc18`, a copy
of `after/arc18` with the same SHA-256, with `arc17` beside it. `CHECK3.md` was not edited; nothing outside `work/` and
this file was written; about one CPU-minute was used.

In the restart tests two things are stand-ins: the fetch copies a made-up panel from a local folder, and the harness
reads it with the true reader, waits, and writes once, at its end, a record of the true shape. `pool18.py` and
`run18.sh` are the files themselves. So these tests show what a restart reads, skips, drops and records. They do not
show that the true harness writes the same file twice: that rests on your test of one panel and on the one cell I ran
again for `CHECK3.md`.

No finding is graded A. Two are B, five C. The restart does what its description says when the folders are those of
the stopped start and the machine was sound until it stopped; both B findings are about what happens otherwise.

## Findings

**1. [B] `run18.sh` with `resume`, `pool18.kept`: a restart takes what lies in the two folders on trust, and nothing
ties it to this run.**

An unbroken run refuses folders that are not empty, which made the header's "every candidate is fetched by this run,
and nothing stale is analysed" a property of the script. With `resume` it is a property of the command typed. A result
file is read when its name (order, package, item), its `dataset` and its `columns` agree and it has `cells`; a data
file is used when a file of its name is there. Neither folder records which freeze list, which pool files or which
start wrote it, and `analysis18.txt` does not say that anything was read (the mark is in `pool.json` and in the part's
log). `pool18.py` run by hand into a folder that holds results does the same.

Witness 1, `work/add_resume.py $B s5`: a file made by hand under candidate 1's name, with errors of 0.001 and 250
subjects, where the panel has 12:

     1 pkgA/Alpha     in               [read from a stopped run]  subjects 250
    the file is untouched: True | the true file of this candidate has 12 subjects

Witness 2, `bash work/add_sh_test.sh $B` (`run18.sh` itself, stand-ins for the three programs), after a first start
with `p1.csv p2.csv`:

    $ bash run18.sh q1.csv q2.csv data out resume
    DONE
       | analysis stand-in: pool files on record ['q1.csv', 'q2.csv']
    $ bash run18.sh p1.csv p2.csv data6 out6 resume        (folders that do not exist)
    DONE
       | start again (resume) <time>

Why B and not A: it takes a wrong folder, or a file put there, and every row read carries the mark. The files it
could meet in practice are those of a rehearsal or of a start under an earlier freeze. Fix: at a first start
`run18.sh` writes into the output folder the SHA-256 of `FREEZE.sha256` and of the two pool files; with `resume` it
stops unless that file is there and the three agree (three lines). `analyse18.py` prints for each part how many
candidates were read from a stopped run.

**2. [B] `pool18.kept`, its docstring: "a whole file for the same dataset and columns is what a new fit would write,
except for the seconds it records" does not hold for a failure that the failing machine caused.**

The guard of a form records whatever the form raises (`real18.cell` and `one18.add`: `except Exception`), a
`MemoryError` or an `OSError` included, as a failed form in a file that is then written whole; the guard of a cell
does the same in `cells_failed`. A restart reads that file. A new start from empty folders, which is the rule in the
text I hold (section 9, step 3), would have fitted the candidate again.

Witness, `work/add_resume.py $B s9` (the stand-in told to record `MemoryError()` for one form in the first start):

     2 pkgA/Beta      in               [read from a stopped run]  subjects 12
    a run that had memory throughout: T18 in the first spread cell of candidate 2: {"rmse": 0.84636474609375}
    the run started again: T18 in the first spread cell of candidate 2: {"error": "MemoryError()", "rmse": null}

By the rules of `analyse18.py` a failed cell of T18 takes the dataset out of the means and counts it behind in every
count. Why B and not A: I made the record by hand. I have not seen the harness record a failure of the machine, and a
process short of memory is more often killed, which leaves no file, and a restart then fits the candidate again. Fix: `kept`
returns None where the file records a failure (a form with `error`, or `cells_failed`), so that such a candidate is
fitted again. A failure of the code then comes back the same; one of the machine does not.

**3. [C] Two things the stopped start had decided are decided again: a fetch that failed, and a harness that raised.**

Neither leaves a file, so the restart tries both again. With a deterministic harness the second comes back the same.
The first can change which of two candidates with the same item name or the same content is in, and it leaves the
other's result file in the folder, unread. `work/add_resume.py $B s4 s6`:

    unbroken run with that failure:
        1 pkgA/Alpha     dropped        could not be fetched: curl: (22) The requested URL returned error: 404
        3 pkgB/Alpha     in               subjects 12
    stopped run: first start killed
    second start: exit 0
        1 pkgA/Alpha     in               subjects 12
        3 pkgB/Alpha     dropped        an earlier candidate with this item name reached the harness
    result files in the folder: ['001_pkgA__Alpha.json', '002_pkgA__Beta.json', '003_pkgB__Alpha.json', ...]

    first start: exit 0
        5 pkgA/Delta     harness failed RuntimeError('the stand-in harness was told to fail')
    second start: exit 0
        5 pkgA/Delta     in               subjects 12

A new start from empty folders fetches again too, so this differs from the unbroken run and not from the old rule.
Fix: one sentence where the text says a candidate that cannot be fetched is left out (it is the last start's fetch
that counts).

**4. [C] `pool18.py`, the download: whole after a killed process (see below); after a power cut I could not check.**

The rename is the last step, but the file is not flushed to disk before `os.replace`, and whether the file system
keeps the content of a new file just renamed through a power cut cannot be tried here. What a restart does with a
data file under its name that is not whole, `work/add_resume.py $B s7` (the whole file has 24 subjects):

    empty:
        1 pkgA/Big       dropped        no row has numbers in the named columns
       fetched by this start: False; sha256 in the record e3b0c44298fc, of the whole file 1631dd71b710
    the first half:
        1 pkgA/Big       in               subjects 12
       fetched by this start: False; sha256 in the record f28745dc8534, of the whole file 1631dd71b710

Nothing compares that hash with anything. Fix: `os.fsync` on the `.part` file before the rename. A cut result file
needs none: it does not parse, and the candidate is fitted again.

**5. [C] `run18.sh`: the appended logs do not show where the second start begins.**

`run_log.txt` does ("start again (resume)"). `one_log.txt`, `multi_log.txt`, `planted_log.txt` and `freeze_check.txt`
are appended with no line between the starts; a candidate read is listed twice, and a candidate the stop cut will
have its cells printed twice (by reading: the harness prints each cell as it ends). The log of the stopped run of
`s1`:

    | 2 pkgA Beta in
    | 1 pkgA Alpha in
    | 1 pkgA Alpha in  (read from a stopped run)
    | 2 pkgA Beta in  (read from a stopped run)
    | 6 pkgA Tiny not eligible 5 subjects with at least 7 observations and an outcome that varies; 8 are needed

No program reads these files. Fix: on a resume, one line echoed into each log before its step.

**6. [C] `build_pool18.py`: marks around the columns of a + list are stripped at the two ends of the field only.**

`work/add_pool.py $B`:

    '`plm`,`Produc`,`state`,`year`,`pcap`+`hwy`+`water`,`gsp`'    now: CANDIDATE plm,Produc,state,year,pcap`+`hwy`+`water,gsp
    'plm,RiceFarms,id,time,"size"+"seed",goutput'                 now: CANDIDATE plm,RiceFarms,id,time,size"+"seed,goutput
    'plm,TwoId,`state`+`county`,year,a+b,y'                       now: CANDIDATE plm,TwoId,state`+`county,year,a+b,y

Each takes one of the twelve places, is not printed, and names columns the file does not have, so `pool18.py` will
leave it out. They were candidates with more marks before; the change mends the usual forms and leaves this one half
mended. Fix: strip the marks around each name of a + list as well, or pass over and print a line in which a field
still holds one. Three forms are as they were before the change, candidates as they stand: typographic quotation
marks (`“plm”,“Curly”,...`), a dash that is not the hyphen directly before the package (`–plm,...`), and a list
number inside backticks (`` `1.plm,...` ``). A star at the end of a middle field is now dropped without a word
(`year*` becomes `year`).

**7. [C] `analyse18.py`, `real18.py`: three lines still speak of the kind used where the count is now of the choice.**

`analyse18.py` lines 168 and 169 print "the control kept the line in {kept} of {len(ctrl)} cells" with the new count,
under expectations that now read "the control's evidence keeps the line". `real18.main` (line 315) prints
"T18n took" and "T18fn took" with `info['kind']`: after a failed whole-fleet fit the log says "took line" for a cell
that B8 counts as having left it. B10 and "kinds T18 took" stay with the kind that made the predictions, as the
docstring now says; section 5 of the text has to say the same, and I have not seen it. Fix: "the control's evidence
kept" in the two lines; `kind_by_evidence` and `kind_by_level_free` in the log line.

## Checked and found sound

**The diff.** `diff -u` of `arc18/` against `after/arc18/` is the given file but for the header lines; the five files
named differ and `fleet18.py`, `one18.py`, `planted18.py`, `excluded.json` do not.

**A. The restart** (`work/add_resume.py $B s1 s2 s3 s8`, `work/add_sh_test.sh`, `work/add_marks.py`).
- (i) A file of another candidate, of other columns, or cut. The name holds order, package and item; `kept` tests
  dataset and columns; the parts have separate folders. On the last rehearsal's file for plm/Grunfeld: "the whole file
  (55549 bytes): taken True; cut at 455 lengths (every 1009th byte and each of the last 400): taken 0"; with zeros in
  place of its second half, for another item name, with the inputs in another order, read as part one, without its
  cells, as a list: none taken. Killed in the middle of writing a result file (`s3`): that candidate is fitted again,
  the one before it is read, and the end is equal to the unbroken run.
- (ii), (iii) A pool of eleven candidates, killed when two result files stood, started again (`s1`): two read, four
  fitted, "pool.json equal to the unbroken run's but for the mark: True; result files equal byte for byte: True; rows
  in order and one for each candidate: True". The mark changes nothing in the analysis: with it on every row of the
  last rehearsal's two `pool.json`, the text and `analysis18.json` are equal to those without. By reading: no use of
  numpy's global generator in `arc18` or `arc17`, and the two switches of the ARC-17 learner are set before each use,
  so a candidate's file does not depend on what its process fitted before. The exceptions are findings 2 and 3.
- (iv) Killed with half of a download written (`s2`): the data folder then holds `pkgA__Delta.csv.part` and no
  `pkgA__Delta.csv`; the second start fetches it again; "the file of candidate 5 is whole: True". `run18.sh` deletes
  a `.part` file left in the data folder (`.part files left: 0`). For a power cut see finding 4.
- (v) `pool.json` is written whole at the end of each start from the pool file, one row a candidate, in order.
  `analyse18.py` reads `pool.json`, the result files it names and `planted.json`, and no log. For the logs see finding 5.
- The duplicate rule. It is applied before any result file is looked at, from the pool file and the data files, at
  every start. In `s1` the five kinds (the same item name from another package, the same content under another name,
  a name on the exclusion list, the item name of a candidate found not eligible, a file that cannot be fetched) get
  the same status and the same detail as in the unbroken run. The exception is finding 3.
- Checks under `resume`. The freeze lists are checked again (a frozen file changed between the starts gives
  `FREEZE-FAIL`), the planted check runs again, and `pool18.py` checks the pool file again. Only the two tests for
  empty folders are skipped (finding 1). Without the word a folder that is not empty is refused; a fifth word other
  than `resume` is refused.

**B. `analyse18.py`** (`work/add_analyse.py $B`: the rehearsal's five panels taken twice, the file checked before
beside the file as it stands).

| the controls' records | before | now |
|---|---|---|
| unchanged | B8 40 of 40, B16 40 of 40 | the same; the two labels are the only lines of the analysis that differ |
| T18n: the evidence takes a curve in 3 cells, in one the whole-fleet fit fails and the line predicts | B8 38 of 40 HOLDS | B8 37 of 40 FAILS; by fleet size 1/4 |
| the same for T18fn | B16 38 of 40 HOLDS | B16 37 of 40 FAILS, B8 40 of 40 |
| T18n failed in one cell, its evidence takes a curve in two | B8 38 of 39 HOLDS | B8 37 of 39 FAILS; by fleet size 1/3 |
| records without the two keys, one T18n cell used a curve | B8 39 of 40 | B8 39 of 40 (falls back on the kind used) |
| one cell without T18n among its forms | `KeyError: 'T18n'` | B8 39 of 39 |
| both evidences take the same curve in 3 cells and its fit fails | 40 of 40, 40 of 40 | B8 37 of 40 FAILS, B16 37 of 40 FAILS |
| each record names a curve under the other evidence's key | 40 of 40, 40 of 40 | 40 of 40, 40 of 40 |

By reading `fleet18.both`: `kind` is the pick or, after a failed fit, the line, so a kind used other than the line is
always the choice, and each record holds both picks. Against the rehearsal's own `analysis18.txt` the new file
differs on twelve lines, the probabilities and the two labels, and in no figure (`work/add_marks.py $B`). The other
readers of `info["kind"]` (the table's "T18 took", B10, the kinds, "T18f took") mean the kind used, as the docstring
says.

**C. `build_pool18.py`** (`work/add_pool.py $B`: 48 lines of six fields and 8 of five, each alone, before and now).
- No line that was passed over becomes a candidate, but one: fields quoted with blanks inside the quotes
  (`" plm "," Blank ",...`), which is the mending meant.
- No well-formed candidate is changed: names with dots, underscores, a leading digit, a + list, a subject of two
  columns, blanks around + and commas come out as before. A field changes only where it begins or ends with a
  quotation mark, a backtick or a star, and the first field also where it begins with a number and a full stop or
  bracket, a dash, a star or a bullet. No R package name begins so. I could not look in the index for a column name
  that begins or ends with one of the marks.
- Of the 22 six-field lines that changed, besides that one: 9 are mended (`1.plm`, `2)plm`, `-plm`, the bullet, the
  three kinds of quotation, backticks, bold); 3 are half mended (finding 6); 3 that were candidates are now passed
  over and printed (`-,-,-,-,-,-`, a bold header, the brief's example in quotation marks); 4 that were passed over in
  silence are now printed (a table row, semicolons, tabs, a sentence with a + sign); one star at a field's end is
  dropped; and a line of numbers (`1.5,2,3,4,5,6`) is a candidate before and now, with another first field. The
  five-field lines go the same way (4 of 8 changed: two mended, a table row now printed, the example in backticks
  now passed over).
- A second line for an item (also in other letter case, also in quotation marks, which the change now sees) and the
  thirteenth line on are dropped without being printed, as the docstring says.

**D. `MAXSUBJ = 100`** (`work/add_maxsubj.py $B`: 400 made-up subjects, 307 of which meet the two conditions).
The draw comes after the conditions (at least N + 2 observations, an outcome that varies) and after the thinning to
60 observations; N is set before it, from all subjects read, and is the same with either limit. The draw is the
first 100 of the shuffle, with seed 18, of the sorted names that qualify: "kept at 100: 100, all of them meet the
conditions: True; kept at 300: 300; the 100 are among the 300: True", the same 100 when the file's rows come in
reverse order, and a fleet of exactly 100 is kept whole. Nothing else in the code reads the constant (lines 53, 86
and 87 of `real18.py`). Part A keeps 300 with seed 17, through the frozen ARC-17 harness (`real17.MAXSUBJ`).

**E. The rest of the diff.** Besides what you listed: a fifth word that is not `resume` now stops the script, where
extra words were ignored; `find ... -delete` and the appending run at a first start too, and change nothing in empty
folders; each candidate's line in a part's log ends with one more blank; `analyse18.py` no longer stops with a
`KeyError` on a cell that has no T18n among its forms (the run always has it). The two docstrings of `real18.py`: the
third start's surface is now described as `CHECK3.md`, finding 12b, asked; "about three times as long" at 7
knots agrees with `dev/checks/knots7_out.txt` (536 s against 167 s over its nine cells) and with the planted world
(72 s against 20 s); "worse than at 6 in the mean" on the development panels agrees with `CHECK3.md`, finding 1 (worse
in 9 of 12 cells, by 0.036).

## Not checked

- The text as it now stands. Of the text I hold, these passages no longer agree with the code: section 9, step 3
  ("it is started again from empty folders and nothing of the stopped run is used"); section 4, part B ("at most 300
  subjects (a fixed seed)") and section 2 ("the fleets of this test can have 300 subjects", "three and a half times
  as long"); the wording of B8 and B16 in section 6; what a line loses, in section 4.1.
- The true harness in a restart: no fit was run. That a second fit writes the same file but for the seconds rests on
  your test of plm/Grunfeld and on the cell I ran again for `CHECK3.md`.
- A power cut (finding 4), and what curl does on the real network.
- The run time with 100 subjects: no fleet above 51 has been fitted here.
- `FREEZE.sha256` is not in `after/`: whether it lists the five changed files.
- Left behind: `work/add_code/` stays, as the scripts load it. `add_resume.py` leaves its folders in `work/add_tmp/`
  (the log quoted in finding 5 is `work/add_tmp/s1_stopped/log.txt`); I removed them after the last run.
