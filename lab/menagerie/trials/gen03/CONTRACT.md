# GEN-03 contract: rail service record, version 1

A verifier receives raw bytes. It must ACCEPT exactly the inputs that satisfy
every rule below and REJECT every other input. It must never crash.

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

3.1 Required members: `service_id`, `operator`, `service_date`, `capacity`,
    `stops`. Optional members: `reserved`, `cancelled`, `notes`. No other
    members are allowed.

3.2 `service_id`: a string of two ASCII capital letters `A`-`Z` followed by
    four ASCII digits `0`-`9`. Example: `NR4417`.

3.3 `operator`: one of the strings `NORTHLINE`, `COASTAL`, `METRO`, in
    exactly that case.

3.4 `service_date`: a string `YYYY-MM-DD` of ASCII digits that names a real
    date in the proleptic Gregorian calendar, from `2025-01-01` to
    `2030-12-31` inclusive.

3.5 `capacity`: an integer from 50 to 1200 inclusive.

3.6 `reserved`: an integer from 0 to `capacity` inclusive.

3.7 `stops`: an array of 2 to 24 objects, in route order. Each object has
    exactly the members `code`, `arr`, `dep` and `platform`:
    - `code`: a string of three ASCII capital letters. All codes in the
      array are distinct.
    - `arr` and `dep`: each is either `null` or a time, which is a string
      `HH:MM` of ASCII digits with `HH` from `00` to `23` and `MM` from `00`
      to `59`. A time stands for HH × 60 + MM minutes after midnight of
      `service_date`. No service crosses midnight.
    - `platform`: an integer from 1 to 12 inclusive.

    Roles:
    - The first stop has `arr` equal to `null` and `dep` a time.
    - The last stop has `arr` a time and `dep` equal to `null`.
    - Every other stop has both times, with `arr` ≤ `dep` and `dep` minus
      `arr` at most 15 minutes (the dwell).

    Order: for every stop after the first, its `arr` is strictly later than
    the previous stop's `dep`.

3.8 `cancelled`: a non-empty array of distinct strings. Each one equals the
    `code` of a stop in `stops` that is neither the first nor the last stop.

3.9 `notes`: a string of at most 200 characters.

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
