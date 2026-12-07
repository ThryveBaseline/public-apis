#!/usr/bin/env python3
"""PBT-01 generator: an off-the-shelf property-based baseline.

    python pbt_generate.py SCHEMA.json EXAMPLES_DIR OUT.jsonl

Input is only a JSON Schema and the contract's valid examples. The schema's
validator is the oracle, so `expect` on every probe is the schema's verdict.
Nothing here knows any contract; it was frozen before any schema existed.

Pinned: hypothesis==6.100.0, hypothesis-jsonschema==0.23.1, jsonschema==4.21.1.

Probes (at most 250):
  valid    the examples, then distinct draws from hypothesis-jsonschema's
           from_schema(schema), derandomized (seeded, no database). Kept only
           if the validator accepts them.
  invalid  keyword-violation mutants in the style of schema-driven negative
           testing. Walk each valid instance alongside the schema
           (properties, patternProperties, additionalProperties, items,
           prefixItems, allOf, local $ref, if/then/else; the first matching
           anyOf/oneOf branch), and at every location break one keyword the
           subschema states: type, minimum, maximum, exclusiveMinimum,
           exclusiveMaximum, minLength, maxLength, pattern, format, enum,
           const, required, additionalProperties: false, minItems, maxItems,
           uniqueItems. Kept only if the validator rejects the result.
           Selected with equal turns per keyword, in first-seen order.
  order    alternate valid and invalid; when one side runs out, the other
           fills the rest.
Serialisation is json.dumps(obj) with its defaults, as a stock harness would
send it. There are no byte-level probes (BOM, bad UTF-8, duplicate names):
a schema harness does not make them.
"""
import copy
import json
import pathlib
import re
import sys

import hypothesis
from hypothesis import HealthCheck, Phase, given, settings
from hypothesis_jsonschema import from_schema
from jsonschema.validators import Draft202012Validator, validator_for

BUDGET = 250
N_DRAWS = 600


def make_oracle(schema):
    cls = validator_for(schema, default=Draft202012Validator)
    val = cls(schema, format_checker=cls.FORMAT_CHECKER)

    def oracle(raw):
        try:
            obj = json.loads(raw.decode("utf-8"))
        except Exception:
            return False
        try:
            return bool(val.is_valid(obj))
        except Exception:
            return False
    return oracle, val


def ser(obj):
    return json.dumps(obj).encode("utf-8")


def draws(schema, n):
    out = []

    @settings(derandomize=True, max_examples=n, database=None, deadline=None,
              phases=[Phase.generate], suppress_health_check=list(HealthCheck))
    @given(from_schema(schema))
    def collect(x):
        out.append(x)
    collect()
    return out


def resolve(root, s):
    seen = 0
    while isinstance(s, dict) and "$ref" in s and isinstance(s["$ref"], str) and s["$ref"].startswith("#"):
        node = root
        for part in s["$ref"][1:].split("/")[1:]:
            node = node[part.replace("~1", "/").replace("~0", "~")]
        rest = {k: v for k, v in s.items() if k != "$ref"}
        s = dict(node, **rest) if rest else node
        seen += 1
        if seen > 50:
            break
    return s if isinstance(s, dict) else {}


def sub_valid(root, val_cls, sub, inst):
    """Is inst valid against a subschema, with the root's local definitions in reach?"""
    if isinstance(sub, bool):
        return sub
    s = dict(sub)
    for k in ("$defs", "definitions"):
        if k in root:
            s.setdefault(k, root[k])
    try:
        return bool(val_cls(s).is_valid(inst))
    except Exception:
        return False


def walk(root, val_cls, inst, sch, path, out):
    sch = resolve(root, sch)
    out.append((path, inst, sch))
    for sub in sch.get("allOf", []):
        walk(root, val_cls, inst, sub, path, out)
    for key in ("anyOf", "oneOf"):
        for sub in sch.get(key, []):
            if sub_valid(root, val_cls, sub, inst):
                walk(root, val_cls, inst, sub, path, out)
                break
    if "if" in sch:
        branch = "then" if sub_valid(root, val_cls, sch["if"], inst) else "else"
        if branch in sch:
            walk(root, val_cls, inst, sch[branch], path, out)
    if isinstance(inst, dict):
        props = sch.get("properties", {})
        pats = sch.get("patternProperties", {})
        addl = sch.get("additionalProperties", True)
        for k, v in inst.items():
            matched = False
            if k in props:
                walk(root, val_cls, v, props[k], path + [k], out)
                matched = True
            for p, ps in pats.items():
                if re.search(p, k):
                    walk(root, val_cls, v, ps, path + [k], out)
                    matched = True
            if not matched and isinstance(addl, dict):
                walk(root, val_cls, v, addl, path + [k], out)
    if isinstance(inst, list):
        pre = sch.get("prefixItems", [])
        items = sch.get("items", None)
        for i, v in enumerate(inst):
            if i < len(pre):
                walk(root, val_cls, v, pre[i], path + [i], out)
            elif isinstance(items, dict):
                walk(root, val_cls, v, items, path + [i], out)
            elif isinstance(items, list) and i < len(items):
                walk(root, val_cls, v, items[i], path + [i], out)


def put(doc, path, value, delete_key=None):
    d = copy.deepcopy(doc)
    if not path and delete_key is None:
        return value
    node = d
    for p in path[:-1] if delete_key is None else path:
        node = node[p]
    if delete_key is not None:
        node.pop(delete_key, None)
    else:
        node[path[-1]] = value
    return d


REPS = {"null": None, "boolean": True, "integer": 0, "number": 0.5, "string": "", "array": [], "object": {}}


def mutants(doc, path, inst, sch):
    """Yield (keyword, new_doc) violating one keyword stated at this location."""
    t = sch.get("type")
    if t is not None:
        allowed = set(t if isinstance(t, list) else [t])
        for name, rep in REPS.items():
            if name not in allowed and not (name == "integer" and "number" in allowed):
                yield "type", put(doc, path, rep)
    if isinstance(inst, (int, float)) and not isinstance(inst, bool):
        if isinstance(sch.get("minimum"), (int, float)):
            yield "minimum", put(doc, path, sch["minimum"] - 1)
        if isinstance(sch.get("maximum"), (int, float)):
            yield "maximum", put(doc, path, sch["maximum"] + 1)
        if isinstance(sch.get("exclusiveMinimum"), (int, float)):
            yield "exclusiveMinimum", put(doc, path, sch["exclusiveMinimum"])
        if isinstance(sch.get("exclusiveMaximum"), (int, float)):
            yield "exclusiveMaximum", put(doc, path, sch["exclusiveMaximum"])
    if isinstance(inst, str):
        if isinstance(sch.get("minLength"), int) and sch["minLength"] > 0:
            n = sch["minLength"] - 1
            yield "minLength", put(doc, path, (inst + "a" * n)[:n])
        if isinstance(sch.get("maxLength"), int):
            n = sch["maxLength"] + 1
            yield "maxLength", put(doc, path, (inst + "a" * n)[:n])
        if isinstance(sch.get("pattern"), str):
            for cand in ("", inst + "!", "!" + inst[1:]):
                try:
                    if not re.search(sch["pattern"], cand):
                        yield "pattern", put(doc, path, cand)
                except re.error:
                    pass
        if isinstance(sch.get("format"), str):
            for cand in ("", inst + "x"):
                yield "format", put(doc, path, cand)
    if "enum" in sch and isinstance(sch["enum"], list):
        for cand in ((inst + "X", "") if isinstance(inst, str) else (None, "")):
            if cand not in sch["enum"]:
                yield "enum", put(doc, path, cand)
    if "const" in sch:
        c = sch["const"]
        yield "const", put(doc, path, (c + "X") if isinstance(c, str) else (None if c is not None else 0))
    if isinstance(inst, dict):
        for r in sch.get("required", []):
            if r in inst:
                yield "required", put(doc, path, None, delete_key=r)
        if sch.get("additionalProperties") is False:
            k = "zz_extra"
            while k in inst:
                k += "_"
            yield "additionalProperties", put(doc, path + [k], 1)
    if isinstance(inst, list):
        if isinstance(sch.get("minItems"), int) and sch["minItems"] > 0:
            yield "minItems", put(doc, path, inst[:sch["minItems"] - 1])
        if isinstance(sch.get("maxItems"), int) and inst:
            yield "maxItems", put(doc, path, (inst * (sch["maxItems"] + 1))[:sch["maxItems"] + 1])
        if sch.get("uniqueItems") is True and inst:
            yield "uniqueItems", put(doc, path, inst + [copy.deepcopy(inst[0])])


def generate(schema, examples):
    oracle, val = make_oracle(schema)
    val_cls = type(val)
    valid, seen = [], set()
    for obj in examples + draws(schema, N_DRAWS):
        raw = ser(obj)
        if raw in seen or not oracle(raw):
            continue
        seen.add(raw)
        valid.append(obj)
    by_kw, order = {}, []
    for doc in valid:
        locs = []
        walk(schema, val_cls, doc, schema, [], locs)
        for path, inst, sch in locs:
            for kw, new in mutants(doc, path, inst, sch):
                raw = ser(new)
                if raw in seen or oracle(raw):
                    continue
                seen.add(raw)
                if kw not in by_kw:
                    by_kw[kw] = []
                    order.append(kw)
                by_kw[kw].append((kw, raw))
    invalid, i = [], 0
    while any(by_kw[k] for k in order) and len(invalid) < BUDGET:
        k = order[i % len(order)]
        if by_kw[k]:
            invalid.append(by_kw[k].pop(0))
        i += 1
    vq = [("v-%03d" % j, ser(o), "ACCEPT", "schema-valid") for j, o in enumerate(valid)]
    xq = [("x-%03d-%s" % (j, kw), raw, "REJECT", "violates " + kw) for j, (kw, raw) in enumerate(invalid)]
    probes = []
    while (vq or xq) and len(probes) < BUDGET:
        if vq:
            probes.append(vq.pop(0))
        if xq and len(probes) < BUDGET:
            probes.append(xq.pop(0))
    return probes


def main():
    schema = json.loads(pathlib.Path(sys.argv[1]).read_text())
    exdir = pathlib.Path(sys.argv[2])
    examples = [json.loads(p.read_text()) for p in sorted(exdir.glob("*.json"))]
    import base64
    lines = [json.dumps({"id": pid, "b64": base64.b64encode(raw).decode(), "expect": exp, "why": why})
             for pid, raw, exp, why in generate(schema, examples)]
    pathlib.Path(sys.argv[3]).write_text("\n".join(lines) + "\n")
    print("wrote %d probes (hypothesis %s)" % (len(lines), hypothesis.__version__))


if __name__ == "__main__":
    main()
