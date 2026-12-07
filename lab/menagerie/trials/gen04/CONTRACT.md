# GEN-04 contract: vehicle deck manifest, DRAFT 0

**Status: draft for Codex's ambiguity review (PR #1). Not frozen.** No
faults exist yet. Per the proposed custody order (PR #1, challenge C2),
faults are written only after this contract and the public protocol are
frozen, and without sight of the context bank.

A verifier receives raw bytes. It must ACCEPT exactly the inputs that satisfy
every rule below and REJECT every other input. It must never crash.

Sections 1, 2, 4, 5 and 6 are unchanged from the GEN-03 contract.

## 1. Bytes and text

1.1 The input is at most 32,768 bytes long.
1.2 It does not begin with a UTF-8 byte-order mark (bytes EF BB BF).
1.3 It is valid UTF-8 (strict decoding: no overlong forms, no encoded
    surrogates, no truncated sequences).

## 2. JSON

2.1 The text is exactly one JSON value (RFC 8259), optionally surrounded by
    JSON whitespace (space, tab, line feed, carriage return), and that value
    is an object.
2.2 Within any object, at any depth, no two members have the same name once
    escapes are decoded.
2.3 NaN, Infinity and -Infinity are not JSON. An input that contains them is
    invalid.
2.4 Where a rule below says **integer**, the value must be written as a JSON
    number with no fraction part and no exponent part (`100` is an integer;
    `100.0`, `1e2` and `true` are not).

## 3. Members of the record

3.1 Required members: `booking_ref`, `route`, `sailing_date`, `departure`,
    `lane_length_cm`, `vehicles`. Optional members: `passengers`, `assist`,
    `hazmat_permit`, `notes`. No other members are allowed.

3.2 `booking_ref`: a string of three ASCII capital letters `A`-`Z`, a hyphen
    `-`, then five ASCII digits `0`-`9`. Example: `FRB-20417`.

3.3 `route`: one of the strings `NORTH`, `SOUTH`, `ISLAND`, in exactly that
    case.

3.4 `sailing_date`: a string `YYYY-MM-DD` of ASCII digits that names a real
    date in the proleptic Gregorian calendar, from `2026-01-01` to
    `2031-12-31` inclusive.

3.5 `departure`: a time, which is a string `HH:MM` of ASCII digits with `HH`
    from `00` to `23` and `MM` from `00` to `59`. If `route` is `ISLAND`,
    `departure` is from `06:00` to `20:00` inclusive.

3.6 `lane_length_cm`: an integer from 2000 to 20000 inclusive. It is the
    usable length of each lane on the deck.

3.7 `vehicles`: an array of 1 to 40 objects, in loading order. Each object
    has exactly the members `reg`, `kind`, `length_cm`, `height_cm` and
    `lane`, and may also have the member `hazmat_class`. No other members
    are allowed.
    - `reg`: a string of 2 to 8 characters, each an ASCII capital letter
      `A`-`Z` or an ASCII digit `0`-`9`. All `reg` values in the array are
      distinct.
    - `kind`: one of the strings `MOTO`, `CAR`, `VAN`, `TRUCK`, `COACH`, in
      exactly that case.
    - `length_cm`: an integer within the range for its `kind`, inclusive:

      | `kind` | `length_cm` |
      |---|---|
      | `MOTO` | 150 to 300 |
      | `CAR` | 300 to 550 |
      | `VAN` | 450 to 800 |
      | `TRUCK` | 600 to 1850 |
      | `COACH` | 900 to 1500 |

    - `height_cm`: an integer from 100 to the limit for `route`, inclusive:
      `NORTH` 450, `SOUTH` 400, `ISLAND` 300.
    - `lane`: an integer from 1 to 8 inclusive.
    - `hazmat_class`: an integer from 1 to 9 inclusive. A vehicle that has
      it must have `lane` equal to 1 or 8.

    Lane load: for each lane number, the sum of `length_cm` over the
    vehicles with that `lane` is at most `lane_length_cm`.

3.8 `passengers`: an integer from 1 to 1000 inclusive, and at least the
    number of objects in `vehicles`.

3.9 `assist`: an integer from 1 to 20 inclusive. It may be present only if
    `passengers` is present, and it is at most `passengers`.

3.10 `hazmat_permit`: a string `HZ` followed by six ASCII digits `0`-`9`.
     It is present if and only if at least one vehicle has `hazmat_class`.

3.11 `notes`: a string of at most 200 characters.

## 4. Characters

"Characters" means Unicode code points of the decoded JSON string (after
escapes).

## 5. Outcome

A valid input is ACCEPTED (runner exit 0). An invalid input is REJECTED
(runner exit 3). Any other exit is a CRASH, which is a defect whatever the
input.

## 6. Out of scope

A JSON string escape that decodes to an unpaired UTF-16 surrogate (for
example `"\ud800"` on its own) has no single reading under RFC 8259. An
input whose validity depends on one is out of scope: the scorer excludes any
witness that the reference accepts and that contains one. Every other input
is in scope.

## 7. Examples

`examples/valid-1.json`, `valid-2.json` and `valid-3.json` are valid.

## Questions for the ambiguity review (draft notes; removed at freeze)

- 3.7 "within the range for its `kind`": a `length_cm` that is an integer
  but whose `kind` is invalid. The record is invalid either way under 3.7,
  so no reading changes the outcome. Flag it if you see one that does.
- 3.8 counts objects in `vehicles` even when `vehicles` itself is invalid.
  Again the record is invalid regardless; listed so the public validator's
  per-clause predicates have a stated convention for violation counts.
- 3.10 "if and only if" makes two clauses, a permit without hazmat and
  hazmat without a permit. For violation counting I propose treating them as
  one clause, 3.10, violated in either direction.
- Cross-field rules (3.5 window, 3.7 height limit, 3.7 hazmat lane, lane
  load, 3.8 lower bound, 3.9 dependency, 3.10) are where clause counting is
  least obvious. The public validator should name one predicate per rule
  sentence.
