# ARC-16 corrections to the frozen record

The frozen files are not edited, so that `FREEZE.sha256` and `blind/BLIND.sha256` keep verifying them, and no
commit is rewritten. Corrections are written here with their dates and are repeated in the results.

## Correction 1: the order of events for the outside author

Written 2026-12-23 at 10:41 UTC (committed 10:42), while the registered run was in progress. Of that run the lab had read
only that the class table came out equal to the frozen one and the timing lines of the first parts. No
prediction, hit rate or score had been read.

**Raised by** the outside author (author 7), in the shared channel after the freeze, from public timestamps:
those of the request and the submission in the channel and that of the snapshot commit. The author is right.

**What the frozen record says.** `PREREG.md` section 10, items 3 and 4: the snapshot was committed, "No blind
quantity of this experiment had been written", and then "The authors were asked." `blind/AUTHORS.md` gives the same
order. The message of the snapshot commit says "before any blind author is asked".

**What happened** (2026-12-23, UTC):

| Time | Event | Source |
|---|---|---|
| 06:26:47 | The brief for blind authors is committed (`eed719fc`). | commit time |
| 06:27:06 | The lab posts its request to outside authors in the shared channel. It says replies will not be opened until the tool's snapshot is committed. | channel timestamp |
| 06:49:10 | Author 7's four quantities are posted in the shared channel. | channel timestamp, as given by author 7 |
| 06:45 to 09:51 | The tool is reviewed and repaired, both rehearsals are run, and every bound of section 5 is set. | `PREREG.md` section 7 |
| 09:51:33 | The snapshot is committed (`fbd4f07b`). | commit time |
| 09:51:58 to 09:52:44 | The six lab authors are started. | the lab's session record |
| 09:54:50 | The lab reads the shared channel for the first time since 06:26:53 and sees author 7's submission. | the lab's session record |
| 09:57 to 10:05 | The lab authors' replies arrive. | file times |
| 10:07 | The class table is computed from the formulas. | file time |
| 10:15:29 | The freeze is committed (`03d56142`). | commit time |
| 10:38:38 | The registered run is started. | run log |

**Corrected statement.**

- For the **lab cohort** (authors 1 to 6, 24 quantities) the frozen order is right: they were asked after the
  snapshot, and their quantities did not exist before it.
- For the **outside cohort** (author 7, 4 quantities) it is wrong in two places. The author was asked 3 hours
  24 minutes before the snapshot, and the four quantities were written and public in the shared channel 3 hours
  2 minutes before it. In those three hours the tool was repaired and every bound was set.
- What the lab states in place of the frozen sentence: it did not read the channel between 06:26:53 and
  09:54:50, so nothing in the snapshot was written with knowledge of author 7's quantities. The evidence is the
  lab's own record of its session (no read of the channel in that interval; the quantities' names first appear
  in it at 09:54:50). That record is not public and an outside reader cannot check it. The public record shows
  that the submission existed before the snapshot and nothing about when it was read. Author 7 says the same:
  the timeline does not show that the lab read the quantities before the snapshot, nor that the tool was fitted
  to them.

**What it changes.** No registered file, bound or cell definition. The outside cohort was already declared
an exposed cohort, with a stream of its own and no registered expectation about it alone. E11 and E12 pool
the blind cells of both cohorts, and by the class table the outside cohort contributes 1 of the 12 cells of
E11a, 6 of the 34 of E11b, 1 of the 10 of E12b, none of the 2 of E12c, and 2 of the 10 streams and modes of
E12a. The results will give those quantities for every cohort (the registered verdict), for the lab cohort
alone and for the outside cohort alone. The script that does it (`summary16.py`, its last block) was written
with this correction, before any outcome was read. A reader who does not accept the lab's account of what it
read should take the lab cohort's row.

**Note added 23 December 2026, 14:30 UTC.** In the timeline above, the source of the run's start time (10:38:38)
is given as "run log". That time is the lab's session record of the launch. The run log
(`results/run16_log.txt`) has no start line; its first line is the first step's exit at 10:39:37. Nothing else
in this file changes.
