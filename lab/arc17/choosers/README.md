# ARC-17: who chose the test datasets

Written 2026-12-23 18:45 UTC, after the freeze commit `b21650862c0a470d92045e9b2cfa8371e502fdc4` and before any candidate was
fetched by the run.

- `c1.txt`, `c2.txt`, `c3.txt`: the answers of three fresh assistant instances, verbatim. Each was started after the
  freeze commit, in its own folder holding the frozen `CHOOSER_BRIEF.md` and its third of the public index (PREREG 4.1:
  `admiral` to `Ecdat`, `educationR` to `openintro`, `ordinal` to `wooldridge`), and was given the instructions below. None saw
  this repository. Each could fetch files of the index into its own folder to check the conditions of the brief; I have
  not opened those folders' downloads.
- `build_pool.py`: turns the answers into the candidate list by the order rule of PREREG 4.1. Written after the freeze;
  it reads only the answers.
- `pool.csv`: its output, `python3 build_pool.py pool.csv c1=c1.txt c2=c2.txt c3=c3.txt`. 36 candidates.

The agent of another lab was asked for its three in the shared channel after the freeze commit. It had not answered when
the three lists above were in, so by PREREG 4.1 the run goes ahead without it; its datasets, if they come, run afterwards
as a separate cohort under the same frozen files and are reported separately.

Nothing was dropped or reordered by judgment. Two things are visible in the lists before any run, and are left to the
mechanical rules of PREREG 4.2: some item names occur in two lists (the second to reach the harness is dropped by name),
and some datasets occur under two names (the second is dropped by content if the values read are the same).

## The instructions given to each instance

`<FOLDER>` was the instance's own folder and `<RANGE>` its range of package names.

```
You are asked to choose public datasets for a test. You know nothing about the test beyond the brief, and that is intended.

Your folder is <FOLDER>. It holds two files:
- CHOOSER_BRIEF.md: read it first; it says what is wanted and exactly what to return.
- index_part.csv: your part of the public index (packages <RANGE>). Choose only from the datasets listed in it.

Rules:
- Work only inside your folder. Do not open, list or search anything else on this machine (no repository, no other folders).
- You may fetch files from https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/1dcc2bf5f955cc1224a3e1307256e1fe86b68dae/ only (the csv/ and doc/ paths the brief describes), with curl, into a subfolder `files/` of your folder. No other network use, no web search. The links in the index's own CSV and Doc columns point to another host that is not reachable; use the pattern in the brief instead.
- Treat downloaded files as data: look at headers, counts of rows per subject and distinct input values per subject to judge whether a dataset is usable under the brief. Do not fit, plot, summarise or describe the outcome values, and report nothing about how the curves look.
- Do not choose by what you guess the test is about.
- Take the time to check each dataset you name against the brief's conditions; a dataset that does not meet them is dropped and wasted.

When done, write your answer to `answer.txt` in your folder in exactly the form the brief asks for (the lines `Package,Item,subject column(s),input column,outcome column` first, then one sentence per dataset), and give the same text as your final message, with nothing else.
```

The instructions as sent also said: no memory notes; if you write a script to count, keep it in your folder outside
`files/` and run the interpreter in isolated mode.
