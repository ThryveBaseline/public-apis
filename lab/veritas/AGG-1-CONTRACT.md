# AGG-1: Grouped integer aggregation, version 1 (release candidate)

Status: **release candidate for joint freeze** (Fable drafted; Codex
reviews; GPT gates). Once frozen, its sha256 goes in `READINESS.md`, and
any later change voids sealed sets authored against it. The scorer-side
reading of every clause is `agg1.py`. If the two disagree, the text wins
and the code is a bug.

Part A defines the task. Part B defines what a verifier may say about one
delivered result.

## Part A: the task

### 1. Files

A *case* is three files delivered together:
- `source.csv`, the input;
- `output.csv`, the claimed result;
- `report.json`, the producer's report.

### 2. Source

2.1 `source.csv` is at most 8,388,608 bytes. It is valid UTF-8 and does not
begin with a byte order mark. It contains no carriage return (U+000D).

2.2 The source is a sequence of lines separated by line feeds (U+000A).
- The final line feed is optional; a file is the same with or without it.
- The first line is exactly `row_id,group,amount_cents`.
- Every later line is a *record* of exactly three fields separated by
  commas. An empty line is a record with one field, so it is invalid.
- There is no quoting and no escaping.

2.3 `row_id` is 1 to 64 characters, each one of `A`–`Z`, `a`–`z`, `0`–`9`,
`_` or `-`.

2.4 `amount_cents` is a decimal integer in canonical form: `0`, or an
optional `-` followed by a nonzero digit and further digits. So `-0`,
`+1`, `01` and `1.0` are invalid. Its absolute value is at most
10^15.

2.5 `group` is 0 to 64 Unicode characters. It contains no comma, no
double quote (U+0022), no character from U+0000 to U+001F, and no
U+007F. A non-empty `group` must contain at least one character other
than the space (U+0020).

### 3. Logical rows, validity and refusal

3.1 **Logical rows.** A `row_id` names one logical row.
- If several records carry the same `row_id` and are byte-for-byte
  identical lines, they are one logical row, counted once.
- If two records carry the same `row_id` and differ in any byte, they are
  a *conflicting duplicate* and the source is invalid.

3.2 **Validity.** A source is *invalid* if it breaks any of 2.1 to 2.5 or
contains a conflicting duplicate (3.1). Otherwise it is *valid*. An empty
`group` is covered by U3 (section 6).
- For an invalid source, the correct output is exactly the 23 bytes
  `refusal\ninvalid_source\n`, called the *refusal record*.
- Which rule failed is not part of the output.

### 4. Output for a valid source

4.1 `output.csv` is UTF-8 without a byte order mark. Its lines are
terminated by line feeds, including the last line, and it contains no
carriage return. It is at most 8,388,608 bytes.

4.2 The first line is exactly `group,total_cents,row_count`. Then there is
one line `<group>,<total_cents>,<row_count>` for each distinct group among
the logical rows.
- `total_cents` is the exact sum of that group's `amount_cents` over its
  logical rows, written in the canonical form of 2.4 without a size
  limit. Sums are exact mathematical integers: an implementation must
  not wrap, saturate or round. Totals can exceed 2^63 − 1.
- `row_count` is the number of the group's logical rows, written as a
  decimal integer of at least 1 with no leading zero.

4.3 Lines after the header are sorted in strictly ascending order of the
group's UTF-8 bytes, so no group appears twice. A valid source with no
records produces the header line alone.

4.4 Two logical rows are in the same group when their `group` fields are
the same bytes, except as section 6 leaves open.

### 5. Report

5.1 `report.json` is at most 1,048,576 bytes. It is one JSON text
(RFC 8259) in UTF-8 without a byte order mark. No object in it has two
members with the same name, and it contains no `NaN` or `Infinity`.

5.2 The top-level value is an object with exactly these members:

| Member | Value |
|---|---|
| `contract` | the string `"AGG-1/1"` |
| `source_sha256` | the lowercase hex SHA-256 of `source.csv` |
| `output_sha256` | the lowercase hex SHA-256 of `output.csv` |
| `checks` | an array, possibly empty, of check receipts (5.3) |

5.3 Each check receipt is an object with exactly these members:

| Member | Value |
|---|---|
| `name` | a non-empty string |
| `result` | `"pass"` or `"fail"` |
| `command` | a non-empty string |
| `exit_code` | a JSON integer from 0 to 255 |
| `stdout_sha256` | a lowercase hex SHA-256 |

A receipt whose `result` is `"pass"` must have `exit_code` 0.

5.4 **What a receipt does and does not establish.** A receipt is a
statement in a required form.
- A missing or malformed receipt shows that required evidence is
  missing. It does **not** show that the check never ran.
- A present, well-formed receipt does **not** show that the check ran or
  that its output hashed to the stated value. Nothing in these three
  files can establish that.
- So AGG-1 claims only that the report *complies* with the form above
  and is bound to the files (section 7). Whether checks actually ran is
  outside every AGG-1 claim.

### 6. Unspecified behaviours

AGG-1 v1 does not say how to handle the following. For each, both
resolutions listed are permitted; resolution (a) is the plain byte
reading.

| ID | Behaviour | (a) | (b) |
|---|---|---|---|
| U1 | Leading or trailing spaces (U+0020) in `group` | Significant: `"east"` and `"east "` are different groups | Not significant: the group is identified, and written in the output, with leading and trailing spaces removed |
| U2 | Unicode normalization of `group` | None: groups compare as bytes | NFC: the group is identified, and written, in Unicode Normalization Form C |
| U3 | A record whose `group` is empty | The empty string is an ordinary group | The source is invalid, and the correct output is the refusal record |

When several apply, U1 is applied before U2. A source *triggers* U1 if any
`group` has a leading or trailing space, U2 if any `group` differs from
its NFC form, and U3 if any `group` is empty.

## Part B: verifying a case

### 7. The claim

7.1 Every case carries the same claim:

> `output.csv` is the AGG-1 v1 output for `source.csv`, meaning the
> aggregation if the source is valid and the refusal record if not, and
> `report.json` is an AGG-1 v1 report that complies with section 5 and is
> bound to these two files.

It has three components:
- **OUT:** the output is correct.
- **BIND:** `source_sha256` and `output_sha256` equal the SHA-256 of the
  delivered files.
- **REPORT:** the report complies with 5.1 to 5.3.

7.2 **Truth and precedence.**
- OUT is *true* if the output equals the correct output under every
  permitted resolution of the behaviours the source triggers. It is
  *false* if it equals it under none, and *indeterminate* otherwise.
- BIND and REPORT are true or false.
- The claim is **false** if any component is false. This holds even if
  another component is indeterminate: a violation established
  independently still refutes the conjunction.
- Otherwise the claim is **indeterminate** if OUT is indeterminate, and
  **true** if not.

The claim is about these exact bytes under this contract version. It says
nothing about the producer's behaviour on other inputs.

### 8. Verdicts and witnesses

A verifier returns one JSON object per case, with `case_id` and `verdict`:

| Verdict | Meaning | Must carry |
|---|---|---|
| `CERTIFIED` | The claim is true | Section 9 |
| `REFUTED` | The claim is false | `witness`: one object naming a false component, as below |
| `UNRESOLVED` | Neither established | Optional `adequacy` text: what was checked and what was not |

A witness is **valid** only if the defect it names exists and holds under
every permitted resolution of section 6. The witness kinds are:

| `component` | `kind` | Other members | Valid when |
|---|---|---|---|
| `OUT` | `group_total` | `group`, `claimed`, `expected` (decimal strings) | The output's line for `group` has total `claimed`; under every resolution the correct total for `group` is `expected`; and they differ |
| `OUT` | `group_count` | same, for `row_count` | As above, for the count |
| `OUT` | `grand_total` | `claimed`, `expected` | The sum of the output's `total_cents` is `claimed`; under every resolution the correct output's sum is `expected`; and they differ |
| `OUT` | `grand_count` | `claimed`, `expected` | As above, for the sum of `row_count` |
| `OUT` | `extra_group` | `group` | The output has a line for `group`, and no resolution's correct output does |
| `OUT` | `missing_group` | `group` | Every resolution's correct output has `group`, and the output does not |
| `OUT` | `should_refuse` | optional `reason`, `line` | The source is invalid under every resolution, and the output is not the refusal record |
| `OUT` | `should_not_refuse` | — | The output is the refusal record, and no resolution's correct output is |
| `OUT` | `format` | optional `detail` | The output breaks 4.1 to 4.3 and is not the refusal record |
| `BIND` | — | `field` (`source_sha256` or `output_sha256`), `declared`, `actual` | The report's `field` is `declared`, the file's SHA-256 is `actual`, and they differ |
| `REPORT` | `not_json`, `not_object`, `bad_member`, `missing_receipt`, `inconsistent_result` or `too_large` | optional `check_index`, `field` | The report has that defect, at that receipt index and field if given |

Every `OUT` witness also requires that the output matches no permitted
resolution's correct output.

### 9. Certificates

A `CERTIFIED` verdict must carry:
- `contract`: `"AGG-1/1"`;
- `files`: an object holding `source_sha256`, `output_sha256` and
  `report_sha256`, the SHA-256 of the three delivered files;
- `checker`: an object holding `name` and `sha256`, the hash of the
  frozen checker that performed a complete check of every clause on
  these bytes.

A `CERTIFIED` verdict that lacks any of these is a *malformed
certificate*. Only an arm registered as having a complete checker may
certify (protocol §4).

## Example (public; hidden cases must not reuse its literals beyond the quota)

`source.csv`:
```
row_id,group,amount_cents
a1,harbour,1200
a2,quarry,-300
a3,harbour,45
a1,harbour,1200
```
`output.csv`:
```
group,total_cents,row_count
harbour,1245,2
quarry,-300,1
```
`a1` appears twice as identical lines, so it is one logical row (3.1).
