# Gaps between schema.json and CONTRACT.md

- 1.1 (at most 32,768 bytes): not expressible, since a schema sees the parsed value, not the bytes. Too loose: an oversized input whose value is valid, such as one padded with whitespace, is accepted. Every schema-valid value serialised compactly is far below the limit.
- 1.2 (no UTF-8 byte-order mark): not expressible at byte level. Too loose: the schema has no say, and only the parser in front of it can reject a BOM.
- 1.3 (strict UTF-8): not expressible at byte level. Too loose: as for 1.2, only the decoder in front of the schema can reject bad bytes.
- 2.1 (exactly one JSON value, only JSON whitespace around it): only "the value is an object" is expressible (`type: object`). Too loose on the text form: trailing data or non-JSON whitespace is left to the parser.
- 2.2 (no duplicate member names, at any depth): not expressible, because a parsed object keeps one value per name. Too loose: `{"capacity": 480, "capacity": 480, ...}` is accepted.
- 2.4 (integer means no fraction and no exponent): JSON Schema `integer` accepts any integral number value. Too loose: `480.0`, `4.8e2`, `1e3` or `-0.0` are accepted wherever the contract says integer (capacity, reserved, platform).
