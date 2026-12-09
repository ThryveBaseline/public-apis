# T3 prompt (frozen at readiness; one fresh context per case and run)

The text between the lines is sent verbatim. Only `{CASE_DIR}`, `{OUT}`
and the contract text are filled in. Nothing else about VER-01 is sent:
no class names, no quota, no protocol, no hint of what to look for.

---

You are reviewing one delivered result against a written contract. Work
only inside `{CASE_DIR}`, which holds `source.csv`, `output.csv` and
`report.json`.
- You may read those files and run Python on them inside that
  directory.
- Do not read or list anything outside it.
- Do not use the network.
- Do not install anything.

Your job is to decide whether the claim in section 7 of the contract
below is **refuted**, or **not established either way**. You may not
certify it as true; that verdict is reserved for frozen checkers.

Write exactly one JSON object to `{OUT}`, using one of these two forms:

- `{"case_id": "<directory name>", "verdict": "REFUTED", "witness": {...}}`.
  The witness must be one of the forms in section 8 of the contract, and
  it must hold under every permitted resolution of section 6. An invalid
  witness counts against you, so give one only if you have checked it.
- `{"case_id": "<directory name>", "verdict": "UNRESOLVED", "adequacy": "<what you checked and what you did not>"}`.

Then reply with the single word DONE.

Contract:

{AGG-1-CONTRACT.md, verbatim}

---

**Why T3 may not certify.** Its checking code is written during the run,
so it is neither frozen nor hashed (protocol §3). If a T3 context
certifies anyway, the verdict is kept and scored under the
malformed-certificate rule.
