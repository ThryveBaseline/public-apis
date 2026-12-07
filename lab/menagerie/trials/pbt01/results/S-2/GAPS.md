# GAPS: contract rules schema.json cannot express exactly

- 1.1 (at most 32,768 bytes): not expressible (byte length); too loose. Every string member is bounded, so no record without padding gets near the limit, but the schema accepts a record padded past the limit with whitespace.
- 1.2 (no UTF-8 byte-order mark): not expressible (bytes before parsing); too loose.
- 1.3 (strict UTF-8: no overlong forms, encoded surrogates or truncated sequences): not expressible (bytes before parsing); too loose.
- 2.1 (exactly one JSON value, only JSON whitespace around it): only "the value is an object" is expressible; too loose about the text around and inside the value, which the schema never sees.
- 2.2 (no duplicate member names at any depth): not expressible, because a parser keeps one value per name and the schema sees only that one; too loose.
- 2.4 (integers written without a fraction or exponent): not expressible, because `100.0` and `1e2` decode to integral numbers that `"type": "integer"` accepts; too loose for `capacity`, `reserved` and `platform`.
- 3.7 (all stop codes distinct): no keyword compares one item's member with another item's member; too strict. `stops` must equal one of 84 fixed, valid timetables (`properties.stops.anyOf`, which includes the three example timetables).
- 3.7 (each stop's `arr` strictly later than the previous stop's `dep`): no keyword compares values across items; too strict, through the same fixed timetables.
- 3.8 (each `cancelled` entry is the code of a middle stop): JSON Schema cannot compare a value with another member's values, and listing every possible code is impractical; too strict. Entries are limited to the pool `CXA`-`CXE`, and each pooled entry is tied exactly to a middle stop with that code (`dependentSchemas.cancelled`).

Every other rule is expressed exactly: 2.3 (NaN and Infinity) holds because every numeric position requires an integer; 3.1-3.6 and 3.9; the rest of 3.7 (2-24 stop objects with exactly `code`/`arr`/`dep`/`platform`, code and time formats, platform range, first/middle/last roles, dwell 0-15 minutes, all in `dependentSchemas.stops`); the rest of 3.8 (non-empty, distinct strings); and 4 (`maxLength` counts code points). Section 6 inputs (unpaired surrogate escapes) are out of scope.
