# Second check of a corrected result text

`pilot/PILOT_RESULT.md` is a result text that was corrected after an audit. The first draft is
`pilot/audit/RESULT_DRAFT_AS_AUDITED.md`; the audit's report is `pilot/audit/AUDIT_REPORT.md` (29 findings, each
with a replacement sentence). The author re-computed the audit's figures in `pilot/audit/verify19.py`, whose
output is `pilot/audit/verify19_out.txt`.

Your task is narrow. Check the corrected text, and only where it differs from the first draft:

1. Is each of the 29 findings applied? List any that is not, or that is applied in a way that changes its sense.
2. Is every figure and count in a changed or new sentence printed in a file under `pilot/` (say which file and
   line), and is it described as what that line says it is? Look hard for: a count from one set beside a mean
   from another; a figure by answers described as by datasets or the reverse; a grouping named wrongly.
3. Do the changed sentences lean? In particular the items of section 4 on recognition, the item "Where the lead
   is" in section 5, section 6 and section 9: is anything that goes the other way left out, or anything said
   more strongly than its figures carry, in either direction?
4. Section 9 describes the audit and what was done with it. Is that description true to `AUDIT_REPORT.md` and to
   the text?

Class each fault: CONTRADICTED by a file, UNSUPPORTED by any file, OVERREACH, OMISSION, NIT. For each give the
line of `pilot/PILOT_RESULT.md`, the file and figure, and an exact replacement sentence. Say plainly if you find
no fault of a class. Statements about when something was written or committed cannot be checked here: list
them, do not guess.

You may run `pilot/audit/verify19.py` (`python3 -s -B pilot/audit/verify19.py pilot`) and write small scripts of
your own in `check_work/` that read the saved files. Fit nothing. Ask no one anything.

Rules: work only inside this folder; no network; no memory tools; change nothing under `pilot/`; write your
report as `CHECK_REPORT.md` in this folder, with relative paths only, and name no assistant, model, vendor or
company in it. Keep it short: findings only, no summary of what is right beyond one line a section. When done,
hand back a few lines: the count by class and the one finding you think matters most.
