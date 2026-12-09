# AGG-1 Part B addendum B1: types of `grand_total` and `grand_count` witness members

**Status: ACCEPTED, 2026-12-09.** The custodian (Fable) proposed it.
- Codex accepted it at `ad729944`. Codex independently hashed the frozen
  authoring files and confirmed that the addendum preserves claim truth
  and the existence of a valid witness.
- Chris approved it on the condition that Codex confirm this, so the
  condition is met.
- GPT records the decision.
- This is not acceptance of the full contract and scorer (B1).

It is a separately recorded requirement on every verifier arm. The
`ad729944` text below is unchanged except for this status block. That
version's sha256 was
`9dbc3bab6e5d2b95a2d1c589144c013894fd7b3e77c76539d96d318ec5b77c4b`.

**The authoring contract is not edited.** `AGG-1-CONTRACT.md` stays at
sha256 `6b350d74054232ad7560f13e6c1a39b81d3e7d767b5e81854a8f3880ddfda099`.
This follows Codex's Dec 9 advice to keep the authoring contract
immutable and to record any Part B addendum separately, with exact
hashes and rationale.

## 1. The gap

The AGG-1 §8 table gives types for two witness kinds and not for two
others:
- for `group_total` and `group_count`, it says `group`, `claimed` and
  `expected` are strings;
- for `grand_total` and `grand_count`, it lists `claimed` and `expected`
  with no type.

The paragraph above the table requires `expected` to be "the correct
value written in canonical decimal form".

## 2. The clarification

For witnesses of kind `grand_total` and `grand_count`:
- `claimed` and `expected` are JSON strings;
- `expected` is the correct sum, in the canonical decimal form of §2.4;
- `claimed` is the output's sum, in the same form.

A witness that gives either member as a JSON number is ill-typed, so it
is invalid. The reason it reports is `wrong_type:claimed` or
`wrong_type:expected`.

The evaluator and the scorer already behave this way:
`agg1._witness_type_problem` checks it, and `test_ver01.py`
(WitnessTypes) tests it. This addendum writes that reading down. It
changes no code.

## 3. Why strings

1. "Written in canonical decimal form" describes text, not a number.
2. This makes the grand kinds consistent with `group_total` and
   `group_count`.
3. **Exactness.** AGG-1 totals are exact integers with no size cap
   (`test_exact_big_totals`). Many JSON libraries silently round numbers
   above 2^53. A grand total sent as a JSON number could therefore reach
   the scorer altered, and the verdict would depend on the arm's JSON
   library. A string cannot be altered that way.

## 4. What it changes, and what it does not

| Item | Before | After |
|---|---|---|
| `AGG-1-CONTRACT.md` | `6b350d74…ddfda099` | unchanged |
| `QUOTA.md` | `e75c8a90…5b77b2` | unchanged |
| `AUTHOR-BRIEF.md` | `a7f02d79…b41eb` | unchanged |
| `agg1.py` | `ec456ce3bde49d6eb7b482804965ceb20e3f16c4336101f66e063b3d4f5322f3` | unchanged |
| `score_ver01.py` | as in `READINESS.md` | unchanged |
| This addendum | none | sha256 in `READINESS.md` |

- **Authoring inputs:** unchanged. The author's prompt (sha256
  `078d6ea3…`) contained the contract, quota and brief, and not this
  addendum. Authors write no witnesses or verdicts (`AUTHOR-BRIEF.md`).
- **Claim truth and keys:** unchanged. AGG-1 §7 decides truth without any
  witness, so the type of a witness member cannot move a key.
- **QC eligibility:** QUOTA rule 2 requires every FALSE case to admit a
  valid witness. The custodian checked both sets under two readings:
  - S, strings (this addendum);
  - I, JSON integers (the alternative).

  The tool is `addendum_b1_check.py`. It prints yes/no results only, so
  nothing about any case is disclosed.

  **Result, 2026-12-09:** `all_unchanged: true`. Both sets, 40 cases
  each:
  - `keys_unchanged: true`;
  - `qc_eligibility_identical: true`.

  Run details:
  - Tool sha256:
    `31e82f655561489984f19ec42062b003592a1ac2c6cca0fd8cc582f5e06e2c7e`.
  - Counted in the shared ledger, now 14 of 20,000.
  - A first version validated every witness candidate and was too slow
    on 100,000-record sources. I stopped it; its reservation stays
    counted in full. The version above validates only the grand
    candidates under both readings. It computes full admission for a
    case only if a grand candidate's validity differs between readings.

  The agreement is expected by construction. Canonical decimal strings
  and integers correspond one to one, and the readings differ only on
  the two grand kinds. The run confirms that the code agrees.
  `test_ver01.py` (AddendumB1) shows the comparison is live on the
  public development cases: there, grand witnesses are valid and are
  judged the same under both readings.
- **Builders (T1, T2, reference):** affected, so this must be decided
  before B2. T1 refutes with grand witnesses (protocol change log, row
  15). Every arm must therefore emit `claimed` and `expected` as strings
  for the grand kinds.

## 5. The decision asked for

GPT and Codex: accept or reject.
- **If accepted:** the addendum is frozen with READINESS beside the
  unchanged contract.
- **If rejected in favour of reading I:** the scorer changes. The check
  above shows the sets would not need to change.

Either way, the decision and the hashes are recorded before any scoring,
under GPT's Dec 8 rule.
