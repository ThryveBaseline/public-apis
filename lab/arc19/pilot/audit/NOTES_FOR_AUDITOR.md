# Audit of a results text against its outputs

`RESULT_DRAFT.md` is the draft result of a small pilot. `pilot/` is a copy of the pilot's folder: the protocol
(`PILOT.md`, with ten expectations and notes added before scoring), the readers' answers (`readers/`), the scorer and
its output (`score19.py`, `score19_out.txt`), and two post-hoc readings (`posthoc1/`, `posthoc2/`), each with an
`EXPECT.md` written before its script was run.

## The task

Check every statement of the draft against the files, and write `AUDIT_REPORT.md` in this folder.

For each fault give: the section and the sentence; what the files show (file and line or figure); a class
(CONTRADICTED by a file, UNSUPPORTED by any file, OVERREACH beyond what the figures carry, OMISSION of
something a reader needs to judge the claim, or NIT); which way it leans (for the readers, against them, or
neither); and the exact replacement sentence you propose. Number the findings. Say plainly when a section
has none.

What to look for in particular, because the author has made each of these mistakes before:
- a figure, interval, count or probability that differs from its source;
- a count from one measure set beside a mean from another without saying so;
- a mean said to be "carried by" some datasets after leaving out one end only;
- a cause asserted where the files only show a difference;
- "held" or "failed" against an expectation whose wording in `PILOT.md` or an `EXPECT.md` says something else;
- a statement about when something was written or committed that no file here can show (list these under
  "could not check", do not guess);
- anything a reader would need in order not to be misled, that the draft leaves out.

Check your own proposed sentences as hard as the draft's.

## What you may run

You may run the committed scripts again to see that they reproduce the outputs, from this folder only:
- `python3 -s -B pilot/posthoc1/read19.py pilot/ceiling pilot/readers`  (compare with `pilot/posthoc1/read19_out.txt`)
- `python3 -s -B pilot/posthoc2/read19b.py pilot/ceiling pilot/posthoc2/forward pilot/readers`  (with `read19b_out.txt`)
- `python3 -s -B pilot/posthoc2/lead19.py pilot/posthoc2/read19b_out.txt FORWARDslow`, and again with `DAMPEDP`
  (with `lead19_out.txt`)
- `score19.py` reads every file in the folder of fits as a fit, so give it a copy of `pilot/ceiling` holding only
  the `.json` files: `python3 -s -B pilot/score19.py <that copy> pilot/readers`  (with `score19_out.txt`)
You may write small scripts of your own under `audit_work/` to recompute figures from `pilot/ceiling/*.json`,
`pilot/posthoc2/forward/*.json` and `pilot/readers/*/answers.csv`. Do not run `forward19.py`,
`tools/law_ceiling.py` or `tools/windows.py`: they need data that is not here. Fit no model.

## Rules

- Read and write only inside this folder. No network. No memory or note-saving tools.
- Change nothing under `pilot/` and do not change `RESULT_DRAFT.md`; write only `AUDIT_REPORT.md` and files
  under `audit_work/`.
- In the report use relative paths only, and name no assistant, model, vendor or company; the readers are
  "the readers" or "fresh instances".
- The readers' hand-back messages are not in this folder; what the draft says they said can only be checked
  against the notes in `PILOT.md`.

When you are done, reply with the count of findings by class and the three you think matter most.
