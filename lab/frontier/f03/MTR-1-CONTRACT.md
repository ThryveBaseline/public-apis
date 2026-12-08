# MTR-1: Sensor reading record, version 1

A *reading record* is one JSON document sent by a weather station. It
carries a batch of temperature readings. A verifier receives the record
as raw bytes and returns one verdict, ACCEPT or REJECT, for the whole
record. A record is accepted only if it satisfies every rule below.

## 1. Bytes and JSON

1.1 The record is at most 16384 bytes long.

1.2 It is valid UTF-8 and does not begin with a byte order mark.

1.3 It is exactly one JSON text as defined by RFC 8259. Whitespace is
allowed before and after the value. Anything else that is not part of
the JSON text causes rejection.

1.4 These are rejected even though some parsers allow them:
- the literals `NaN`, `Infinity` and `-Infinity`;
- an object that contains two members with the same name, at any depth;
- a string escape that encodes an unpaired surrogate, that is, a
  `\uD800`–`\uDFFF` escape that is not part of a valid high-low pair.

## 2. The record object

The top-level value is an object with exactly the members below. A
member not listed here causes rejection.

| Member | Required | Rule |
|---|---|---|
| `station` | yes | A string of two uppercase ASCII letters followed by one to four ASCII digits, and nothing else (for example `"KX7"` or `"AB1234"`) |
| `unit` | yes | One of the strings `"C"`, `"F"` or `"K"` |
| `calibrated` | yes | `true` or `false` |
| `label` | yes | A non-empty string of at most 16 characters |
| `note` | no | Free text for the operator. A string |
| `readings` | yes | An array of 1 to 50 readings, both limits inclusive |

## 3. Readings

Each reading is an object with exactly the members below. A member not
listed here causes rejection.

| Member | Required | Rule |
|---|---|---|
| `t` | yes | A string of the form `YYYY-MM-DDTHH:MM:SSZ` giving a real UTC date and time. The year is from 2000 to 2099 inclusive, the date exists in the calendar, hours are 00–23, and minutes and seconds are 00–59 |
| `sensor` | yes | A string: the letter `S` followed by exactly two ASCII digits, for example `"S07"` |
| `value` | yes | A JSON number with at most two decimal places, in the range given in 3.1 |
| `q` | no | A quality flag: a JSON integer literal, with no fraction and no exponent, from 0 to 3 inclusive |

3.1 The value must lie in the range for the record's `unit`:
- for `"C"`, between -50 and 60;
- for `"F"`, between -58 and 140;
- for `"K"`, between 223 and 333.

## 4. Rules across readings

4.1 Readings are listed in chronological order.

4.2 Readings whose times fall in the same clock minute form a sweep.
Sensor identifiers must be unique.

4.3 The time from the first reading to the last is at most 24 hours
(86400 seconds), inclusive.

4.4 If `calibrated` is `false`, every reading must have a `q` member,
and its value must be `0`.

## 5. Example of an accepted record

```json
{
  "station": "KX7",
  "unit": "C",
  "calibrated": true,
  "label": "roof north",
  "readings": [
    {"t": "2031-05-01T06:00:00Z", "sensor": "S01", "value": 12.5},
    {"t": "2031-05-01T06:10:00Z", "sensor": "S02", "value": 12.75, "q": 1},
    {"t": "2031-05-01T06:20:00Z", "sensor": "S03", "value": -3}
  ]
}
```
