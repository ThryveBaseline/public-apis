# AGG-1 ambiguity sweep 1 (pre-freeze, release candidate 1 to 2)

Custodian: Fable, 2026-12-09. Purpose: find wording in the AGG-1 contract
that two careful implementers could read differently, *before* the
contract freezes and an author builds hidden cases against it. This
applies F-03's closing lesson: declarations locate ambiguity, and
disagreement among capable readers does not.

## Method

| Item | Value |
|---|---|
| Text swept | `AGG-1-CONTRACT.md` release candidate 1, sha256 `7733543b93a0a98869eb65ac7c40b2a79aa613b958b1580a988069fed7e33a67` (commit `f8b7e098`), embedded verbatim in the prompt |
| Prompt | `prompt.txt`, sha256 `b1287d63d4779637cf9e2ef3cc85c8449e5f0803bbc03d1a3e9bfe3d61f0107b` |
| Readers | 3 fresh contexts, from 3 different model tiers, run in parallel. Each was told to read `prompt.txt` once and use no other tool. For every ambiguity it listed WHERE, ISSUE, READINGS and a concrete INPUT on which the readings give different verdicts |
| Isolation audit | Each transcript's tool calls were listed. Each reader made exactly one `Read`, of `prompt.txt`, plus its hand-back. There were no other reads, no shell and no network |
| Reports | `reader-1.txt` (27 items), `reader-2.txt` (27 items), `reader-3.txt` (36 items), verbatim |
| Budget | 3 contexts, as allocated in `READINESS.md` |

## Result

There were **90 findings, which settle into 25 decisions. None was
rejected.** Every finding pointed at real slack in the text. Some were
minor: R2-5 was verdict-neutral, and R1-12 asked about a redundancy.
Each was still settled in the text, not dismissed.

| Found by | Decisions |
|---|---|
| All three readers | 15 (D01–D06, D08–D10, D12, D13, D15–D17, D21) |
| Two readers | 6 (D07, D11, D14, D18, D19, D20) |
| One reader | 4 (D22–D25, all reader 3) |

This is a post-hoc observation, with no planted ground truth, so it
supports no recall figure. Readers agreed heavily on *where* the text was
loose. In F-03, readers agreed heavily on *how to read* a loose text.
These are different questions.

## Decisions

Clause numbers refer to release candidate 2. `Rk-n` is reader k's item n.

| # | Decision | Contract | Findings |
|---|---|---|---|
| D01 | Lines are split at every LF, and exactly one empty piece after a final LF is discarded. `H\n\n` is invalid. An empty file and a lone `\n` have no header and are invalid | 2.2 | R1-1, R1-2, R2-5, R3-4, R3-5 |
| D02 | Character means a Unicode scalar value, and lengths count characters. UTF-8 is as RFC 3629 defines it. Noncharacters, unassigned code points and C1 controls are allowed. A digit is ASCII only | Terms, 2.5 | R1-3, R1-4, R2-2, R2-3, R3-8, R3-9 |
| D03 | Every validity rule applies to the source as written, before any resolution. Conflicting duplicates are judged by bytes, even if U1(b) or U2(b) would merge their groups | 2.6, 3.1 | R1-5, R1-6, R2-4, R3-10, R3-11 |
| D04 | A resolution is one global choice per triggered behaviour. There are 2^k of them, and none varies per record | 6 | R1-7, R2-16, R3-26 |
| D05 | NFC is pinned to Unicode 15.1.0. Case sets use only groups whose NFC agrees between 3.2.0 and 15.1.0 | 6; QUOTA rule 9 | R1-8, R2-17, R3-27 |
| D06 | The output form is the explicit rules F1–F7, the only grounds for a `format` witness. There is no output size cap and no output group length limit, because NFC can lengthen a group. A line may begin with a comma. `format` applies whatever the source | 4.4, 8 | R1-9, R1-27, R2-6, R2-23, R3-13, R3-29 |
| D07 | Sorting uses the group as written. The order is lexicographic by unsigned bytes, with a proper prefix first | 4.2, F7 | R2-7, R3-14 |
| D08 | JSON names and string values are decoded before comparison. Lone surrogates are rejected. `NaN` and `Infinity` are rejected as tokens only. Nesting is limited to 32 levels (see below) | 5.1 | R1-10, R1-11, R1-12, R2-8, R2-9, R3-15, R3-16, R3-17 |
| D09 | `exit_code` is a lexical integer with no sign, fraction or exponent, so `-0`, `0.0`, `1e1` and `true` fail. A `fail` result may carry any exit code | 5.3 | R1-13, R1-14, R2-10, R2-11, R3-18, R3-19 |
| D10 | BIND is string equality with the lowercase digest. It is false when the report breaks 5.1 or is not an object, or when the member is absent. Its witness's `declared` is then `null` | 7.1, 8 | R1-15, R2-14, R2-18, R3-23, R3-24, R3-25 |
| D11 | The claim cites 5.1–5.3. 5.4 adds no requirement | 5.4, 7.1 | R1-16, R3-20 |
| D12 | There is a table of report defect kinds with an evaluation order. `bad_receipt` replaces the undefined `missing_receipt`. An empty `checks` complies. `too_large` does not mask other kinds | 5.2, 5.5 | R1-17, R2-12, R2-13, R2-15, R3-20, R3-22 |
| D13 | `check_index` counts from 0, and `field` is a member name. `reason`, `line` and `detail` are advisory and never checked | 8 | R1-18, R1-19, R2-20, R2-21, R3-33 |
| D14 | Aggregation witness kinds need every resolution's correct output to be an aggregation, so U3 sources admit none | 8 | R1-20, R3-28 |
| D15 | The witness kinds are not complete. A false claim can have no valid witness, and then UNRESOLVED is the most a verifier can return. Quality control requires a valid witness for every false case | 8; QUOTA rule 2 | R1-21, R2-19, R3-28 |
| D16 | A parseable output is defined. `claimed` is the field text as written, `expected` is canonical decimal, and they are compared as text | 8 | R1-22, R2-22, R3-30 |
| D17 | A malformed certificate is one with a missing or wrong member. Extra members are ignored. `checker.sha256` is the hash of the registered entry file. The protocol decides scoring and who may certify | 9 | R1-23, R1-24, R2-24, R2-25, R2-26, R3-35, R3-36 |
| D18 | A verdict object carries `case_id` as a string and ignores members it does not name. The BIND witness `kind` is ignored. How verdicts are collected is the protocol's concern | 8 | R1-25, R3-31, R3-32, R3-34 |
| D19 | An empty group meets 2.5, and U3 decides. A refusal for a U3 source is OUT-indeterminate | 2.5, 3.2 | R1-26, R3-12 |
| D20 | A case is exactly three files, each possibly empty. A directory missing one is not a case | 1 | R2-1, R3-3 |
| D21 | External references are named: the hash is over this file's committed bytes, and literal reuse is governed by QUOTA rule 6 | header, Example | R1-24, R2-27, R3-2 |
| D22 | Where the text leaves a point open on purpose (section 6), `agg1.py` enumerates every permitted reading. It never picks one | header | R3-1 |
| D23 | Duplicate lines are compared without their line feeds, so a last line with no final LF can equal an earlier line | 3.1 | R3-6 |
| D24 | REPORT checks form, and BIND checks value. A well-formed wrong digest complies with 5.2 and makes BIND false | 5.2, 7.1 | R3-21 |
| D25 | Canonical amounts take "zero or more" further digits, so `5` and `-7` are valid | 2.4 | R3-7 |

Every decision has a test, `test_ver01.Sweep1.test_dNN_*`, or is
covered by an existing one (D11, D18, D20 and D21 are text-only).

## Defects in the scorer that the sweep exposed

Release candidate 1's `agg1.py` disagreed with the text or crashed in
eight places. Each one is fixed, and each fix has a test:

1. The output grammar applied source-side group rules, including the
   64-character limit, to outputs. So a correct U2(b) output (64 ×
   U+0958 normalizes to 128 characters) would have been called
   malformed (D06).
2. No BIND witness could be valid for an unparseable report, although
   BIND is false there (D10).
3. The BIND reader accepted `NaN`, a byte order mark and lone surrogates,
   while the REPORT reader rejected them, so the two components saw
   different reports (D08, D10).
4. `-0` was accepted as exit code 0 (D09).
5. Output parsing used a right split, so `a,b,5,1` parsed as group
   `a,b`, and internal empty lines were skipped (D16).
6. An unlisted receipt member was reported as `bad_member` with an index
   (D12).
7. `too_large` masked every other report defect (D12).
8. **Found by the new tests, not by any reader:** a report nested
   1,048,577 arrays deep crashed the evaluator with a recursion error.
   The contract now limits nesting to 32 levels, which RFC 8259 section 9
   permits, and the evaluator scans depth without recursion before
   parsing (D08).

## What this sweep does not establish

- Release candidate 2 has **not** been re-swept. Its new sentences could
  carry new ambiguity. The next independent check is Codex's review for
  the joint freeze (blocker B1). A second sweep is possible if the freeze
  review asks for one, at 3 more contexts.
- Zero rejections does not mean the contract is now unambiguous. It
  means these three readers found nothing that should stay loose.
- The readers saw no code. Whether `agg1.py` matches release candidate 2
  is checked by the 47 conformance tests and by Codex's independent
  reference before scoring (QUOTA, quality control).
