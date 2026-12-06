# Shipment Manifest Contract, v1 (CHIMERA-BLIND-01)

A conforming verifier **accepts** an input exactly when it is a valid
manifest as defined below, **rejects** every other input, and **never
crashes**, whatever bytes it is given. This document is the only ground
truth for validity in this challenge.

## 1. The input

1. The input is a sequence of raw bytes, at most **65,536 bytes** long.
2. It must decode as **UTF-8**, with no byte-order mark.
3. The decoded text must be exactly one JSON text (RFC 8259) whose
   top-level value is an **object**. Whitespace is allowed wherever
   RFC 8259 allows it. The non-JSON tokens `NaN`, `Infinity` and
   `-Infinity` make an input invalid.
4. **No object at any depth may contain the same member name twice.**

## 2. Definitions

- **Integer**: a JSON number written with no fraction part and no exponent
  part. `5` is an integer. `5.0`, `5e0`, `"5"`, `true` and `false` are not.
- **Pattern**: where a rule gives a pattern, the whole string must match
  it. `[0-9]` means an ASCII digit and `[A-Z]` an ASCII capital letter; no
  other characters count as digits or letters.
- **Decimal string**: a JSON string of the form `[0-9]+\.[0-9][0-9]`, read
  as an exact decimal number, e.g. `"12.50"` is twelve and a half exactly.
- **Characters**: lengths of strings count Unicode code points after JSON
  unescaping.

## 3. Top-level members

Required members: `manifest_id`, `warehouse`, `shipped_on`, `lines`,
`total_weight_g`, `declared_value`. Optional members: `hazmat_class`,
`notes`. No other members are allowed.

| member | rule |
|---|---|
| `manifest_id` | string matching `MF-[0-9]{6}` |
| `warehouse` | one of the strings `"ATL"`, `"DEN"`, `"SEA"`, `"PHX"` |
| `shipped_on` | string matching `[0-9]{4}-[0-9]{2}-[0-9]{2}` that names a real calendar date (Gregorian, leap years included) from 2020-01-01 to 2030-12-31 inclusive |
| `lines` | array of **1 to 50** line objects (section 4) |
| `total_weight_g` | integer (see the cross-field rules) |
| `declared_value` | decimal string matching `[0-9]{1,9}\.[0-9]{2}` (see the cross-field rules) |
| `hazmat_class` | when present: one of the strings `"3"`, `"8"`, `"9"` (see the cross-field rules) |
| `notes` | when present: a string of at most **200** characters; any characters are allowed |

## 4. Line objects

Each line is an object with exactly these members, no more and no fewer:

| member | rule |
|---|---|
| `sku` | string matching `[A-Z]{3}-[0-9]{4}` |
| `qty` | integer from **1 to 999** inclusive |
| `unit_weight_g` | integer from **1 to 50000** inclusive |
| `unit_value` | decimal string matching `[0-9]{1,7}\.[0-9]{2}` |
| `hazmat` | `true` or `false` |

## 5. Cross-field rules

1. Every `sku` is **unique** within the manifest.
2. `total_weight_g` equals the sum over all lines of `qty × unit_weight_g`.
3. `declared_value`, read as an exact decimal, equals the sum over all
   lines of `qty × unit_value`, computed exactly.
4. `hazmat_class` is **present if and only if at least one line has
   `hazmat: true`**. A manifest with no hazardous lines must not carry
   `hazmat_class`.

## 6. Scope notes

- Inputs whose validity would depend on unpaired UTF-16 surrogate escapes
  (such as `"\ud800"`) are **out of scope** and excluded from scoring.
- An integer member whose value lies outside its stated range is simply
  invalid; no rule depends on numbers beyond those ranges being
  representable.

## 7. Examples

`examples/valid-1.json`, `valid-2.json` and `valid-3.json` are valid
manifests. They show the common shape and are not a complete test set.
