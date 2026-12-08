# F-03 reader prompt (identical for all readers; `{DIR}` is the reader's own empty directory)

You are implementing a validator from a written contract.

Rules for this task:
- Work only in the directory `{DIR}`. Do not read, list or search any file
  or directory outside `{DIR}`.
- Do not use the network or any web tool.
- Use only the contract text below and your own knowledge.

Task:
1. Write `{DIR}/accepts.py` defining `accepts(raw: bytes) -> bool`. It
   returns `True` exactly when the contract says the record is accepted.
   - Use only the Python 3 standard library.
   - The function must never raise. Return `False` for anything the
     contract rejects.
2. Write `{DIR}/DECISIONS.json`: a JSON array with one entry for every
   place where you judged that the contract text allows more than one
   reasonable reading.
   - Each entry has this form:
     `{"where": "<section number such as 4.2, or a member name such as label>", "issue": "<one sentence>", "choice": "<the reading you implemented>"}`.
   - If you found no such place, write `[]`.
3. You may test your own code with `python3` inside `{DIR}`.

When you are done, reply with the single line `DONE`.

CONTRACT:

(the full text of `MTR-1-CONTRACT.md` follows, verbatim)
