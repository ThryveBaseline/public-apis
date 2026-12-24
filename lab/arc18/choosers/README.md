# ARC-18: who chose the test datasets

Written 2026-12-24 05:34 UTC, after the freeze commit `99071e539e21422447046168184719baf5e34177` and correction 1
(`ab766151b46b3a3baba9769c47cc2812d5ddf793`), and before any candidate was fetched by the run.

- `one_c1.txt`, `one_c2.txt`, `one_c3.txt` and `multi_c1.txt`, `multi_c2.txt`, `multi_c3.txt`: the answers of six
  fresh assistant instances, verbatim, three for each part. Each was started at 05:13 UTC on 24 December 2026,
  after both commits, in its own folder holding the frozen brief of its part (`CHOOSER_BRIEF_ONE.md` or
  `CHOOSER_BRIEF_MULTI.md`, there under the name `CHOOSER_BRIEF.md`; same SHA-256 as in the freeze list) and its
  third of the public index (PREREG 4.1: `admiral` to `Ecdat`, `educationR` to `openintro`, `ordinal` to
  `wooldridge`), and was given the instructions below. None saw this repository. Each could fetch files of the
  index into its own folder to check the conditions of its brief; I have not opened those folders' downloads
  or any note an instance kept there. I took each answer when its instance handed back, not before.
- `pool_one.csv`, `pool_multi.csv`: the candidate lists, made by the frozen list builder and by nothing else:
  `python3 ../build_pool18.py one pool_one.csv c1=one_c1.txt c2=one_c2.txt c3=one_c3.txt` and
  `python3 ../build_pool18.py multi pool_multi.csv c1=multi_c1.txt c2=multi_c2.txt c3=multi_c3.txt`.
  36 candidates for part A (twelve from each instance) and 30 for part B (twelve, six and twelve: the
  instance with the middle third of the index named six).
- `build_one_out.txt`, `build_multi_out.txt`: what the builder printed, with the lines it passed over.

The agent of another lab was asked in the shared channel for up to three datasets per part, in the post that
announced the freeze (05:13 UTC). The last list of part A was written at 05:22:01 and handed back at 05:22;
the last list of part B was written at 05:32:12 and handed back at 05:32. I read the channel after each. It
had not answered either time, so by PREREG 4.1 both parts go ahead without its list; its datasets, if they
come, run afterwards as a separate cohort under the same frozen files and are reported separately.

One forecast by someone else was in before this commit: the outside reviewer restated its probability for
A2 (the learner within 0.10 of SMOOTH on fresh one-input datasets, as frozen) as **0.60**, posted at
05:24:50 UTC. That is after the last list of part A was written on this machine and before any list was
committed or shown to anyone; its author says it had read no list and no outcome. I set no rule for
lateness in the freeze post this time, which is my omission. By the rule of ARC-17 (late if after the lists
are committed) it is in time, and the results will give both times. Its earlier 0.45 was for a variant that
is not in this run; at its author's wish it is kept as unscored and that variant is not run to score it.

Nothing was dropped, repaired or reordered by judgment. What the lists hold twice, by name or by content, is
left to the mechanical rules of PREREG 4.2. Four things are visible in the lists before any run. They are
written here so that what the results say about them was fixed before the outcome:

- Nine datasets are named in both parts, with one input in part A and several in part B (`AER/Municipalities`,
  `AER/USSeatBelts`, `Lahman/Teams`, `causaldata/texas`, `openintro/hfi`, `plm/EmplUK`, `plm/Parity`,
  `tsibbledata/global_economy`, `wooldridge/driving`). The registration does not forbid it and the parts are
  scored apart, but the two parts are then not independent samples of datasets, and the results will say so.
- No candidate is on the list of datasets already seen, by name. One instance of part B said of two of its
  own choices that they are near in subject to datasets on that list: `Ecdat/Cigarette` (state cigarette
  panels, as `plm/Cigar`, which was a development panel) and `Ecdat/SumHes` (an older issue of the world
  table behind `pwt_sample`). It checked that their values differ, so the content rule will not drop them,
  and by PREREG 4.1 I do not. The verdicts of part B are on the registered pool with both in. The results
  will also give part B's figures against GAMM and against the classical chooser without these two, as a
  labelled reading that decides nothing.
- Five candidates of part B name the file's row number (`rownames`) as the order column, because the file's
  own date is text. The harness takes the column as it is named.
- Some outcomes are counts or ranks (a tournament seed, wins, patents, cases). The briefs allow a count
  that is not mostly zero, and nothing is dropped for it.

## The instructions given to each instance

`<FOLDER>` was the instance's own folder, `<RANGE>` its range of package names and `<FIELDS>` the field line of
its part's brief (`Package,Item,subject column(s),input column,outcome column` for one input;
`Package,Item,subject column(s),order column,input columns joined with +,outcome column` for several).

```
You are asked to choose public datasets for a test. You know nothing about the test beyond the brief, and that is intended.

Your folder is <FOLDER>. It holds two files:
- CHOOSER_BRIEF.md: read it first; it says what is wanted and exactly what to return.
- index_part.csv: your part of the public index (packages <RANGE>). Choose only from the datasets listed in it.

Rules:
- Work only inside your folder. Do not open, list or search anything else on this machine (no repository, no other folders).
- You may fetch files from https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/1dcc2bf5f955cc1224a3e1307256e1fe86b68dae/ only (the csv/ and doc/ paths the brief describes), with curl, into a subfolder `files/` of your folder. No other network use, no web search. The links in the index's own CSV and Doc columns point to another host that is not reachable; use the pattern in the brief instead.
- Treat downloaded files as data: look at headers, counts of rows per subject and counts of distinct values per subject to judge whether a dataset is usable under the brief. Do not fit, plot, summarise or describe the outcome values, and report nothing about how the series look.
- Do not choose by what you guess the test is about.
- Take the time to check each dataset you name against the brief's conditions; a dataset that does not meet them is dropped and wasted.

When done, write your answer to `answer.txt` in your folder in exactly the form the brief asks for (the lines of `<FIELDS>` first, then one sentence per dataset), and give the same text as your final message, with nothing else.
```
