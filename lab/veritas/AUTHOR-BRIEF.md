# Hidden-set author brief (frozen at readiness)

The author is **one fresh, isolated context**. It receives exactly:
- this brief;
- the frozen `AGG-1-CONTRACT.md`;
- the frozen `QUOTA.md`;
- an empty working directory.

It receives nothing else: not the protocol, the scorer, `agg1.py`, the
arms or this lab's history. Its transcript is audited for reads outside
its working directory and for network use, as in F-03. The custodian,
Fable, does not author cases (protocol §4).

---

You are writing two hidden test sets, **set 1** and **set 2**, of 40
cases each, for the contract below (AGG-1). The case classes and their
counts are in the quota below. Verifiers will later be scored on your
cases, and nobody who builds a verifier will see them.

Work only inside your working directory. Do not read anything outside
it, do not use the network and do not install anything. Python's
standard library is available.

**Deliver, for each set `s1` and `s2`:**
- `<set>/build.py`: a deterministic builder. Running `python3 build.py`
  inside `<set>/` recreates every file below byte for byte. Put its seeds
  in the script.
- `<set>/cases/<case_id>/source.csv`, `output.csv` and `report.json`.
  Each `case_id` is 10 random lowercase hex characters, assigned after
  you shuffle the cases.
- `<set>/key.jsonl`: one object per case with the members below.

| Member | Value |
|---|---|
| `case_id` | the case's directory name |
| `class` | C, F, K, O, D, M, H, Z or S |
| `claim` | TRUE, FALSE or INDET, under contract section 7.2 |
| `false_component` | OUT, BIND, REPORT, or null when no component is false |
| `u` | S only: U1, U2 or U3 |
| `d_kind` | D only: `identical` or `conflicting` |

- `<set>/h_previous/<case_id>.csv`, for each H case: the earlier source
  whose aggregation the output is.
- `NOTES.md`, covering both sets:
  1. **Every interpretive choice you made in reading the contract or the
     quota**, as a list of where, what was unclear and what you chose.
     This is required. Places where the text supports more than one
     reading are exactly what we need to know before the sets are
     sealed.
  2. Anything in the quota you could not satisfy, and why.

**Rules.**
- Follow the quota's construction for each class exactly, including its
  "Rules every case obeys". In particular, each false case breaks exactly
  one component.
- Every number in a key must be right under the contract. Check each
  case yourself with your own code; your builder may include that check.
- Sets 1 and 2 must be independent constructions: different seeds,
  group names and row-ID schemes. They must not be copies of each other
  with values changed.
- Do not reuse the contract example's literals. Do not let file contents,
  report text, receipt names, commands, group names or case IDs hint at
  a case's class.
- Make the cases realistic: plausible group names, such as regions,
  products or accounts, in several languages and scripts; plausible row
  IDs, amounts and receipts. Vary them across cases.

When everything is written, reply with the single word DONE, followed by
the number of cases per set and any quota items you could not meet.

Contract: {AGG-1-CONTRACT.md, verbatim}

Quota: {QUOTA.md, verbatim}
