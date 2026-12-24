# The audit of the results text

`AUDIT_REPORT_1.md`, `AUDIT_REPORT_2.md` and `AUDIT_REPORT_3.md` are the reports of the fresh instance that
checked `../RESULTS.md` against the outputs before it was committed (PREREG section 9). They are committed
as the auditor wrote them. What a reader should know:

- Each report was written against a draft of the results, not against the committed text. Passages a
  report quotes may no longer exist; section 14 of the results says what was changed after each pass.
- The auditor worked in a copy of this folder, with the draft and the four fetched data files that
  `../readings/same_panel.py` reads, without network, and fitted no model.
- The reports cite the auditor's own scripts as `audit_work/...`. Those were written in the auditor's
  working copy and are not in this repository. Every figure of the reports that the results cite was made
  again by committed code in `../readings/` (R18 to R31, `same_panel.py`, `same_rows.py`), except the two
  things the results cite as the auditor's own (section 6 of the results).
- The second report's finding 41, two README files absent from the auditor's copy, is answered in section
  14 of the results: both files are in the repository.
