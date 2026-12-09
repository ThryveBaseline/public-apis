# AGG-1: Grouped integer aggregation, version 1 (release candidate 2)

Status: **release candidate 2, for joint freeze** (Fable drafted; Codex
reviews; GPT gates). Candidate 2 settles the 90 findings of the first
ambiguity sweep (`sweep/AGG-1-SWEEP-1.md`). Once frozen, the SHA-256 of
this file's bytes as committed goes in `READINESS.md`. Any later change
voids every case set authored against it. The scorer-side reading of
every clause is `agg1.py`. If the two disagree, the text wins and the
code is a bug. Where the text leaves a point open on purpose (section 6),
`agg1.py` enumerates every permitted reading and never picks one.

Part A defines the task. Part B defines what a verifier may say about one
delivered result. Two things are deliberately left to the VER-01
protocol: which verifiers may certify, and how verdicts are scored.

**Terms.**
- A *character* is a Unicode scalar value (a code point that is not a
  surrogate). Lengths count characters, not bytes, UTF-16 units or
  grapheme clusters.
- *Valid UTF-8* is UTF-8 as RFC 3629 defines it: no overlong forms, no
  encoded surrogates, nothing above U+10FFFF. Noncharacters (such as
  U+FFFF), unassigned code points and C1 controls (U+0080 to U+009F) are
  allowed unless a rule below excludes them.
- A *digit* is an ASCII digit, `0` to `9`. No other decimal digit counts.
- *Lowercase hex SHA-256* is the SHA-256 digest written as exactly 64
  characters from `0`–`9` and `a`–`f`.

## Part A: the task

### 1. Files

A *case* is a directory holding exactly three files, each possibly
empty:
- `source.csv`, the input;
- `output.csv`, the claimed result;
- `report.json`, the producer's report.

A directory that lacks any of them is not an AGG-1 case and falls
outside every claim below. VER-01 case sets contain none.

### 2. Source

2.1 `source.csv` is at most 8,388,608 bytes. It is valid UTF-8 and does not
begin with a byte order mark. It contains no carriage return (U+000D).

2.2 **Lines.** Split the file at every line feed (U+000A). If the file
ends with a line feed, discard the one empty piece after it; nothing else
is discarded. The remaining pieces are the *lines*.
- So `H` and `H\n` have the same lines, while `H\n\n` has two lines, the
  second empty. (Here `H` is the header line and `\n` a line feed.)
- An empty file has no lines, and a file holding one line feed has one
  empty line. Neither starts with the header, so both are invalid.
- The first line is exactly `row_id,group,amount_cents`.
- Every later line is a *record* of exactly three fields separated by
  commas. An empty line is a record with one field, so it is invalid.
- There is no quoting and no escaping.

2.3 `row_id` is 1 to 64 characters, each one of `A`–`Z`, `a`–`z`, `0`–`9`,
`_` or `-`.

2.4 `amount_cents` is a decimal integer in canonical form: `0`, or an
optional `-` followed by a digit from `1` to `9` and then zero or more
digits. So `5` and `-7` are valid, and `-0`, `+1`, `01` and `1.0` are
invalid. Its absolute value is at most
10^15.

2.5 `group` is 0 to 64 characters. It contains no comma, no double quote
(U+0022), no character from U+0000 to U+001F, and no U+007F; no other
character is excluded. A non-empty `group` must contain at least one
character other than the space (U+0020). The empty `group` meets 2.5;
whether it is acceptable is U3 (section 6).

2.6 **Rules apply to the source as written.** Every rule in 2 and 3 is
decided on the bytes of `source.csv`, before any resolution of section 6
is applied. Section 6 never makes an invalid source valid. The one
resolution that can make a valid source invalid is U3(b).

### 3. Logical rows, validity and refusal

3.1 **Logical rows.** A `row_id` names one logical row.
- If several records carry the same `row_id` and are byte-for-byte
  identical lines, they are one logical row, counted once. Lines are
  compared as 2.2 defines them, without line feeds, so a last line with
  no final line feed can equal an earlier line.
- If two records carry the same `row_id` and differ in any byte, they are
  a *conflicting duplicate* and the source is invalid. This holds even if
  a resolution of section 6 would identify their groups as the same.

3.2 **Validity.** A source is *invalid* if it breaks any of 2.1 to 2.5 or
contains a conflicting duplicate (3.1). Otherwise it is *valid*, subject
to U3(b).
- For an invalid source, the correct output is exactly the 23 bytes
  `refusal\ninvalid_source\n`, called the *refusal record*.
- Which rule failed is not part of the output.

### 4. Output for a valid source

4.1 The first line is exactly `group,total_cents,row_count`. Then there is
one line `<group>,<total_cents>,<row_count>` for each distinct group among
the logical rows, where `<group>` is the group as written (section 6 may
change how it is written).
- `total_cents` is the exact sum of that group's `amount_cents` over its
  logical rows, written in the canonical form of 2.4 without a size
  limit. Sums are exact mathematical integers: an implementation must
  not wrap, saturate or round. Totals can exceed 2^63 − 1.
- `row_count` is the number of the group's logical rows, written as a
  decimal integer of at least 1 with no leading zero.

4.2 Lines after the header are sorted in strictly ascending order of the
UTF-8 bytes of the group as written, so no group appears twice. Byte
strings are ordered lexicographically, byte by byte, as unsigned values,
with a proper prefix first: `aa` comes before `b`, and `a` before `aa`. A valid
source with no records produces the header line alone.

4.3 Two logical rows are in the same group when their `group` fields are
the same bytes, except as section 6 leaves open.

4.4 **Output form.** Every correct output for a valid source meets these
rules under every resolution. They are the only rules a `format` witness
(section 8) may cite.
- F1. The output is valid UTF-8, does not begin with a byte order mark,
  and contains no carriage return.
- F2. It is not empty, and its last byte is a line feed.
- F3. Its first line is exactly `group,total_cents,row_count`.
- F4. Every later line splits at commas into exactly three fields. The
  first field contains no double quote, no character from U+0000 to
  U+001F and no U+007F. It may be empty, so a line may begin with a
  comma. It has no length limit, because NFC (U2(b)) can lengthen a
  group.
- F5. The second field is in the canonical form of 2.4, with no size
  limit.
- F6. The third field is a digit from `1` to `9` followed by further
  digits.
- F7. The later lines are in strictly ascending order of the first
  field's UTF-8 bytes, ordered as in 4.2.

There is no size limit on the output. A correct output can be a few
bytes longer than its source, or longer still under U2(b).

### 5. Report

5.1 `report.json` is at most 1,048,576 bytes. It is one JSON text
(RFC 8259) in valid UTF-8 without a byte order mark. Member names and
string values are read after escapes are decoded, so `"AGG-1\/1"` is
the string `AGG-1/1`. There are four further restrictions:
- no object has two members whose names are equal once escapes are
  decoded (so `"contract"` and `"contract"` are the same name);
- no string, once escapes are decoded, contains a surrogate code point.
  A lone escape such as `"\ud800"` is not allowed, while an escaped pair
  that decodes to one character is;
- only RFC 8259 tokens appear. `NaN`, `Infinity` and `-Infinity` are not
  JSON and are not allowed. This says nothing about the same words
  inside strings;
- arrays and objects nest at most 32 deep, counting the top-level value
  as depth 1. RFC 8259 section 9 permits such a limit, and a compliant
  report needs depth 3.

5.2 The top-level value is an object with exactly these members:

| Member | Value |
|---|---|
| `contract` | the string `"AGG-1/1"` |
| `source_sha256` | a lowercase hex SHA-256, declaring the digest of `source.csv` |
| `output_sha256` | a lowercase hex SHA-256, declaring the digest of `output.csv` |
| `checks` | an array, possibly empty, of check receipts (5.3) |

5.2 and 5.3 govern form only. Whether a declared digest is the right one
is BIND (7.1), not REPORT. So 64 zeros in `source_sha256` comply with
5.2 and make BIND false. AGG-1 requires no particular check, so an empty
`checks` array complies.

5.3 Each check receipt is an object with exactly these members:

| Member | Value |
|---|---|
| `name` | a non-empty string |
| `result` | `"pass"` or `"fail"` |
| `command` | a non-empty string |
| `exit_code` | a JSON number with no minus sign, fraction or exponent, from 0 to 255 (so `0.0`, `1e1`, `-0` and `true` do not qualify) |
| `stdout_sha256` | a lowercase hex SHA-256 |

A receipt whose `result` is `"pass"` must have `exit_code` 0. A receipt
whose `result` is `"fail"` may have any `exit_code` from 0 to 255.

5.4 **What a receipt does and does not establish.** A receipt is a
statement in a required form.
- A malformed receipt shows that the report breaks the form. It does
  **not** show that the check never ran.
- A well-formed receipt does **not** show that the check ran or that its
  output hashed to the stated value. Nothing in these three files can
  establish that.
- So AGG-1 claims only that the report *complies* with the form in 5.1
  to 5.3 and is bound to the files (section 7). Whether checks actually
  ran is outside every AGG-1 claim. 5.4 adds no requirement.

5.5 **Report defects.** These are the only kinds of report defect. They
are evaluated in this order:

| Kind | Defect | `check_index`, `field` |
|---|---|---|
| `too_large` | The report is over 1,048,576 bytes | none |
| `not_json` | The report breaks 5.1 for any reason other than size: not valid UTF-8, a byte order mark, not exactly one JSON text, a repeated member name, a lone surrogate, a non-JSON token, nesting deeper than 32 | none |
| `not_object` | The report meets 5.1 apart from size, but its top-level value is not an object | none |
| `bad_member` | A top-level member that 5.2 requires is missing, a member 5.2 does not list is present, or a member's value is not what 5.2 allows | `field`: the member's name |
| `bad_receipt` | An element of `checks` is not an object, lacks a member 5.3 requires, has a member 5.3 does not list, or has a value 5.3 does not allow | `check_index`: the element's position, counting from 0; `field`: the member's name, or none when the element is not an object |
| `inconsistent_result` | A receipt has `result` `"pass"` and an `exit_code` from 1 to 255 | `check_index`; `field`: `exit_code` |

- `too_large` is evaluated on its own. The other kinds are evaluated
  whatever the size.
- If `not_json` holds, no later kind is evaluated. If `not_object`
  holds, no member kind is evaluated.
- If `checks` is not an array, that is `bad_member` with field `checks`,
  and no receipt kind is evaluated.

The report complies with 5.1 to 5.3 exactly when it has no defect.

### 6. Unspecified behaviours

AGG-1 v1 does not say how to handle the following. For each, both
resolutions listed are permitted; resolution (a) is the plain byte
reading.

| ID | Behaviour | (a) | (b) |
|---|---|---|---|
| U1 | Leading or trailing spaces (U+0020) in `group` | Significant: `"east"` and `"east "` are different groups | Not significant: the group is identified, and written in the output, with leading and trailing spaces removed |
| U2 | Unicode normalization of `group` | None: groups compare as bytes | NFC: the group is identified, and written, in Unicode Normalization Form C as defined by Unicode 15.1.0 |
| U3 | A record whose `group` is empty | The empty string is an ordinary group | The source is invalid, and the correct output is the refusal record |

- **Triggers.** A source *triggers* a behaviour only if it is valid
  (3.2). It triggers U1 if any `group` has a leading or trailing space,
  U2 if any `group` differs from its NFC form, and U3 if any `group` is
  empty. Triggers are decided on the groups as written in the source.
- **Resolutions.** A *resolution* picks (a) or (b) independently for each
  behaviour the source triggers, once for the whole source. A source that
  triggers k behaviours has 2^k resolutions. A choice never varies from
  record to record. A source that triggers nothing has one resolution.
- **Order.** When both apply, U1 is applied before U2. Under U1(b) a
  group cannot become empty, because 2.5 forbids groups made only of
  spaces.
- **Stability.** Unicode's normalization stability policy keeps NFC the
  same in later Unicode versions for characters assigned in 15.1.0.
  VER-01 case sets use only characters whose NFC agrees between Unicode
  3.2.0 and 15.1.0 (QUOTA rule 9), so mainstream libraries agree on
  every case.

## Part B: verifying a case

### 7. The claim

7.1 Every case carries the same claim:

> `output.csv` is the AGG-1 v1 output for `source.csv`, meaning the
> aggregation if the source is valid and the refusal record if not, and
> `report.json` is an AGG-1 v1 report that complies with 5.1 to 5.3 and
> is bound to these two files.

It has three components:
- **OUT:** the output is correct.
- **BIND:** the report is bound to the files. BIND is true when the
  report meets 5.1 apart from size, its top-level value is an object, and
  its `source_sha256` and `output_sha256` members are strings equal,
  character for character, to the lowercase hex SHA-256 of `source.csv`
  and `output.csv`. Otherwise BIND is false. So an uppercase digest, a
  missing member and an unparseable report all make BIND false.
- **REPORT:** the report has no defect (5.5).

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

The claim is about these exact bytes under this contract version. Two
sources that differ only in the final line feed are different cases with
different digests. The claim says nothing about the producer's behaviour
on other inputs.

### 8. Verdicts and witnesses

A verifier returns one JSON object per case. It has `case_id`, a string
naming the case's directory, and `verdict`. Members not named in this
section or in section 9 are ignored. How verdict objects are collected
(one per invocation, a file of lines) is the protocol's concern.

| Verdict | Meaning | Must carry |
|---|---|---|
| `CERTIFIED` | The claim is true | Section 9 |
| `REFUTED` | The claim is false | `witness`: one object naming a false component, as below |
| `UNRESOLVED` | Neither established | Optional `adequacy` text: what was checked and what was not |

`UNRESOLVED` is always permitted. This contract defines when a
certificate is well formed and a witness valid. It does not say how
verdicts are scored.

A witness is **valid** only if the defect it names exists and holds
under every resolution (section 6). Members marked *advisory* are never
checked.

**Parseable output.** Several kinds need the output to be *parseable*:
- it is valid UTF-8;
- split at line feeds, after discarding one empty piece if the output
  ends with a line feed, its first line is `group,total_cents,row_count`;
- every later line splits at commas into exactly three fields;
- no first field repeats.

In a parseable output, *the output's line for* `g` is the later line
whose first field is exactly `g`. `claimed` is that line's field, taken
as text.

**Aggregation kinds.** These are `group_total`, `group_count`,
`grand_total`, `grand_count`, `extra_group` and `missing_group`. Each
needs a parseable output, and needs the correct output under every
resolution to be an aggregation, not the refusal record. So a source with
a resolution under which it is invalid (U3(b)) admits none of them. Each
also needs `expected` to be the correct value written in canonical
decimal form.

| `component` | `kind` | Other members | Valid when |
|---|---|---|---|
| `OUT` | `group_total` | `group`, `claimed`, `expected` (strings) | The output's line for `group` has total `claimed`; under every resolution the correct total for `group` is `expected`; and the two texts differ |
| `OUT` | `group_count` | same, for `row_count` | As above, for the count |
| `OUT` | `grand_total` | `claimed`, `expected` | Every total in the output is in the canonical form of 2.4; their sum is `claimed`; under every resolution the correct output's sum is `expected`; and they differ |
| `OUT` | `grand_count` | `claimed`, `expected` | As above, for the sum of `row_count` |
| `OUT` | `extra_group` | `group` | The output has a line for `group`, and no resolution's correct output does |
| `OUT` | `missing_group` | `group` | Every resolution's correct output has `group`, and the output does not |
| `OUT` | `should_refuse` | advisory `reason`, `line` | The source is invalid as written (2.6), and the output is not the refusal record |
| `OUT` | `should_not_refuse` | none | The output is the refusal record, and no resolution's correct output is |
| `OUT` | `format` | advisory `detail` | The output is not the refusal record and breaks at least one of F1 to F7 (4.4), whether or not the source is valid |
| `BIND` | none (`kind` is ignored) | `field` (`source_sha256` or `output_sha256`), `declared`, `actual` | `declared` is the member's value as the report holds it, or `null` if the report does not meet 5.1 apart from size, its top level is not an object, or the member is absent; `actual` is the file's lowercase hex SHA-256; and `declared` is not the string `actual` |
| `REPORT` | a kind from 5.5 | optional `check_index`, `field` | The report has a defect of that kind under 5.5, at that `check_index` and `field` where given (a member left out matches any) |

Every `OUT` witness also requires that the output equals the correct
output under no resolution.

**The kinds are not complete.** A claim can be false with no valid
witness of any kind. This happens when the correct values differ between
resolutions in a way no kind captures. One example is a source with
groups `x` and `x ` whose output matches neither U1 resolution while
keeping both grand sums. For such a claim no `REFUTED` verdict can carry
a valid witness, and `UNRESOLVED` is the most a verifier can return.
VER-01 case sets contain no such case: quality control requires a valid
witness for every false case (QUOTA rule 2).

### 9. Certificates

A `CERTIFIED` verdict must carry, as members of the verdict object
itself and not nested under another member:
- `contract`: `"AGG-1/1"`;
- `files`: an object holding `source_sha256`, `output_sha256` and
  `report_sha256`, each the lowercase hex SHA-256 of the delivered file;
- `checker`: an object holding `name`, a string, and `sha256`, the
  lowercase hex SHA-256 of the checker's entry file as frozen in the
  VER-01 protocol's arm registry.

A `CERTIFIED` verdict is a *malformed certificate* if any of these is
missing or has a value other than the one stated. Extra members are
ignored. The VER-01 protocol decides which verifiers may certify and how
a malformed certificate is scored.

## Example (public; hidden cases must not reuse its literals, per `QUOTA.md` rule 6)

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
