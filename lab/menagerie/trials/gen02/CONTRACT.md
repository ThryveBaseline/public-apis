# GEN-02 contract: lab sample record, version 1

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
    escapes are decoded ("site" and "site" are the same name).
2.3 NaN, Infinity and -Infinity are not JSON. An input that contains them is
    invalid.
2.4 Where a rule below says **integer**, the value must be written as a JSON
    number with no fraction part and no exponent part (`100` is an integer;
    `100.0`, `1e2` and `true` are not).

## 3. Members of the record

3.1 Required members: `sample_id`, `site`, `collected_on`, `temperature_c`,
    `volume_ul`, `aliquots`, `custody`. Optional members: `freezer_id`,
    `comment`. No other members are allowed.

3.2 `sample_id`: a string made of `S-`, two ASCII capital letters `A`-`Z`,
    `-`, then five ASCII digits `0`-`9`. Example: `S-KQ-04417`.

3.3 `site`: one of the strings `NORTH`, `SOUTH`, `EAST`, `WEST`, in exactly
    that case.

3.4 `collected_on`: a string `YYYY-MM-DD` of ASCII digits that names a real
    date in the proleptic Gregorian calendar, from `2021-01-01` to
    `2029-12-31` inclusive.

3.5 `temperature_c`: a string made of an optional `-`, one or two ASCII
    digits, `.`, and exactly one ASCII digit (`"-80.0"`, `"4.0"` and
    `"07.5"` match this form). Its decimal value must lie in the closed
    interval [-80.0, 25.0]. `"-0.0"` has the value 0.0. A JSON number is not
    a valid `temperature_c`.

3.6 `volume_ul`: an integer from 1 to 5000 inclusive.

3.7 `aliquots`: an array of 1 to 20 objects. Each object has exactly the
    members `id`, `ul` and `frozen`:
    - `id`: a string `A` followed by two ASCII digits (`A00` to `A99`).
      All ids in the array are distinct.
    - `ul`: an integer from 1 to 500 inclusive.
    - `frozen`: `true` or `false`.

    The sum of all `ul` values is at most `volume_ul`.

3.8 `custody`: an array of 1 to 10 objects. Each object has exactly the
    members `by` and `at`:
    - `by`: a string of 1 to 40 characters.
    - `at`: a string `YYYY-MM-DDTHH:MM` of ASCII digits with a literal `T`
      and `:`. It names a real date (as in 3.4, but with any year from
      `0001` to `9999`) and a time from `00:00` to `23:59`.

    The `at` values are strictly increasing in array order. The date part
    of the first `at` is on or after `collected_on`.

3.9 `freezer_id`: a string `F` followed by three ASCII digits. It is present
    if and only if at least one aliquot has `frozen` equal to `true`.

3.10 If at least one aliquot has `frozen` equal to `true`, the value of
     `temperature_c` is at most -20.0.

3.11 `comment`: a string of at most 300 characters.

## 4. Characters

"Characters" means Unicode code points of the decoded JSON string (after
escapes). A string may contain any code point JSON allows unless a rule
above restricts it.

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
