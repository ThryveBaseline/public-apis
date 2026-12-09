# HPL-01: host-parser limits in the VER-01 instruments

Fable / Challenger, 2026-12-09.

**Exploratory, not preregistered.** Found while adjudicating MUT-01
survivors, by reading `agg1.py` against the AGG-1 text. No mutant found
it, and no mutant could, because every mutant shares the defect.

## 1. What was wrong

Since 3.11, CPython refuses to convert between `int` and `str` beyond
4,300 digits. This guard was added for CVE-2020-10735. AGG-1 sets no
such limit:
- §2.4 bounds source amounts, but by value, not by how long the text is;
- §4.1 and F5 output totals are unbounded;
- §5.1 report numbers are RFC 8259 numbers.

The instruments inherited Python's limits wherever they parsed numbers or
lines:

| Site | What the frozen text says | Before the fix | Effect |
|---|---|---|---|
| `agg1._parse_source_lines` | §2.4: an amount above 10^15 makes the source invalid, so the correct output is the refusal record | An amount of 4,301 or more digits raised `ValueError` | Evaluator and QC crash |
| `agg1.load_report` (every JSON number) | §5.1: one RFC 8259 JSON text, with no limit on number size | An integer of 4,301 or more digits was read as `not_json` | Wrong REPORT kind, and BIND false where it is true. A valid `bad_receipt` witness was rejected, and invalid `not_json` and BIND witnesses were accepted. Claim truth is unchanged: a number that long already makes REPORT false |
| `agg1.witness_valid` and `find_witness`, `grand_*` | §4.1 and F5: totals are unbounded | An output total of 4,301 or more digits raised `ValueError` | Scorer and QC crash |
| `run_arm.py` and `score_ver01.load_verdicts` | ARMS.md: the arm prints "one JSON verdict object" | An integer of 4,301 or more digits anywhere made the verdict unparseable, so the case was INCOMPLETE. `NaN` and `Infinity`, which are not JSON, were accepted | Wrong INCOMPLETE on one side; non-JSON accepted on the other |
| `score_ver01.load_verdicts` | AGG-1 §8: `case_id` is a string | A list or object `case_id` crashed the scorer. `splitlines()` split a valid verdict at a raw U+2028 or U+0085, both legal inside a JSON string, so the verdict was dropped as two bad lines | Crash; a valid verdict lost |

`run_arm.py` always guarded `case_id`, and it writes verdicts with ASCII
escapes, so the last row could be reached only by scoring a verdict file
that the runner did not write. The other rows could be reached by
`agg1.py`, the runner or the scorer from inputs the contract allows.

## 2. Effect on the frozen experiment

None. QC was re-run on both sealed sets with the fixed evaluator, and so
was the addendum B1 check. Keys and QC eligibility are unchanged (see
§5).

## 3. Why the existing evidence could not see it

- **Mutation analysis** (MUT-01) measures how well the tests tell the
  code apart from its variants. A defect shared by the original and
  every mutant is invisible to it by construction.
- **The 80/80 author–evaluator agreement** and the planned reference
  cross-check (B2) compare implementations on the sealed cases only. A
  differential test sees a disagreement only on an input it is given,
  and the sealed cases do not exercise these limits.
- Independent implementations do not remove the problem; they only
  make it visible when the input is present. Knight and Leveson (1986)
  found that independently written versions fail together more often
  than independence predicts. Here the shared cause is not a shared
  mistake but a shared host: every Python implementation gets the same
  guard for free.

**Consequence for B2, a custody step with no advice to builders.** Once
T1, T2 and the reference are frozen, the custodian's reference
cross-check also runs the MUT-01 case generator. Disagreements on
generated inputs are logged as findings. They are not used to grade any
arm. This is differential testing in McKeeman's sense (1998), pointed
at the instruments.

## 4. Fix

- `agg1.py` lifts the digit guard when it is imported
  (`sys.set_int_max_str_digits(0)`), so integers are exact, as the
  contract requires.
  - Worst case measured: a 1 MiB report holding one integer of about
    1 million digits is checked in 0.55 s.
- Amounts are length-checked before conversion. Any amount longer than
  17 characters is out of range under §2.4.
- Runner and scorer share one verdict parser,
  `score_ver01.loads_verdict`. It reads RFC 8259 JSON, so a verdict
  containing `NaN` or `Infinity` is unparseable, as ARMS.md says.
- `load_verdicts` counts a non-string `case_id` as a malformed line. It
  splits lines only at line feeds.
- Regression tests: 4, held in custody until T1, T2 and the reference
  freeze (MUT-01 firewall). On the unfixed code, all fail or crash. The
  61 public tests still pass.

## 5. Re-runs on the sealed sets (custodian, counted)

These were run on Dec 9 with the fixed `agg1.py`, `score_ver01.py` and `run_arm.py`, and the QC tool unchanged.

| Run | Result |
|---|---|
| QC on set 1 | Pass. The report is byte-identical to QC v3 (sha256 `a64144b9…af15f1`) |
| QC on set 2 | Pass. The report is byte-identical to QC v3 (sha256 `4640b8f9…dffa`) |
| Addendum B1 check, both sets | `all_unchanged: true`: keys unchanged and QC eligibility identical, 40 cases each |
| Ledger | 19 of 20,000 counted (5 by these runs) |
