"""Build ARM/schema.json for the GEN-03 contract.

usage: build_schema.py OUT.json [--no-seeds] [--approx]
"""
import json
import random
import string
import sys

LETTERS = string.ascii_uppercase

# ---------------------------------------------------------------- leaves
TIME_RE = "^(?:[01][0-9]|2[0-3]):[0-5][0-9]$"
CODE_RE = "^[A-Z]{3}$"
SID_RE = "^[A-Z]{2}[0-9]{4}$"
# real dates 2025-01-01 .. 2030-12-31; 2028 is the only leap year in range
DATE_RE = ("^(?:20(?:2[5-9]|30)-(?:(?:0[13578]|1[02])-(?:0[1-9]|[12][0-9]|3[01])"
           "|(?:0[469]|11)-(?:0[1-9]|[12][0-9]|30)"
           "|02-(?:0[1-9]|1[0-9]|2[0-8]))"
           "|2028-02-29)$")

# Python's `$` also matches before a final "\n", so the length is pinned too.  It
# is pinned with `not`, which keeps these malformed-string mutants out of the
# harness's minLength/maxLength queues (pattern mutants already cover them).
TIME = {"type": "string", "pattern": TIME_RE, "not": {"type": "string", "minLength": 6}}
CODE = {"type": "string", "pattern": CODE_RE, "not": {"type": "string", "minLength": 4}}
PLATFORM = {"type": "integer", "minimum": 1, "maximum": 12}


def stop_schema():
    return {
        "type": "object",
        "required": ["code", "arr", "dep", "platform"],
        "additionalProperties": False,
        "properties": {
            "code": CODE,
            "arr": {"type": ["string", "null"], "pattern": TIME_RE,
                    "not": {"type": "string", "minLength": 6}},
            "dep": {"type": ["string", "null"], "pattern": TIME_RE,
                    "not": {"type": "string", "minLength": 6}},
            "platform": PLATFORM,
        },
    }


ROLE_FIRST = {"properties": {"arr": {"type": "null"}, "dep": {"type": "string"}}}
ROLE_MID = {"properties": {"arr": {"type": "string"}, "dep": {"type": "string"}}}
ROLE_LAST = {"properties": {"arr": {"type": "string"}, "dep": {"type": "null"}}}


def roles_by_length():
    # Rule 3.7 roles: first {arr null, dep time}, middle {both times}, last {arr time, dep null}.
    out = []
    for n in range(2, 25):
        out.append({"minItems": n, "maxItems": n,
                    "prefixItems": [ROLE_FIRST] + [ROLE_MID] * (n - 2) + [ROLE_LAST]})
    return out


# ------------------------------------------------- time comparisons (hidden)
def char_pat(pos, cls):
    return "^" + "." * pos + cls


def rng_cls(lo, hi):
    return "[%d-%d]" % (lo, hi) if lo != hi else str(lo)


# digit positions in HH:MM, with the largest digit each can take
DIGITS = [(0, 2), (1, 9), (3, 5), (4, 9)]


def pair_leaf(k, dep_pat, arr_pat):
    return {"prefixItems": [True] * k + [
        {"properties": {"dep": {"pattern": dep_pat}}},
        {"properties": {"arr": {"pattern": arr_pat}}},
    ]}


def later_than(k):
    """stops[k+1].arr > stops[k].dep, for well-formed times (lexicographic = numeric)."""
    def gt(i):
        pos, top = DIGITS[i]
        return [pair_leaf(k, char_pat(pos, str(d)), char_pat(pos, rng_cls(d + 1, top)))
                for d in range(0, top)]

    def eq(i):
        pos, top = DIGITS[i]
        return [pair_leaf(k, char_pat(pos, str(d)), char_pat(pos, str(d))) for d in range(0, top + 1)]

    node = {"anyOf": gt(3)}
    for i in (2, 1, 0):
        node = {"anyOf": gt(i) + [{"allOf": [{"anyOf": eq(i)}, node]}]}
    return node


def minute_set(lo, hi):
    return "^...(?:" + "|".join("%02d" % m for m in range(lo, hi + 1)) + ")"


def dwell():
    """arr <= dep <= arr + 15 for a stop with both times (no midnight crossing)."""
    same_hour = {"anyOf": [{"properties": {"arr": {"pattern": "^%02d" % h},
                                           "dep": {"pattern": "^%02d" % h}}} for h in range(24)]}
    min_diff = {"anyOf": [{"properties": {"arr": {"pattern": "^...%02d" % m},
                                          "dep": {"pattern": minute_set(m, min(m + 15, 59))}}}
                          for m in range(60)]}
    next_hour = {"anyOf": [{"properties": {"arr": {"pattern": "^%02d" % h},
                                           "dep": {"pattern": "^%02d" % (h + 1)}}} for h in range(23)]}
    min_wrap = {"anyOf": [{"properties": {"arr": {"pattern": "^...%02d" % m},
                                          "dep": {"pattern": minute_set(0, m - 45)}}}
                          for m in range(45, 60)]}
    return {"anyOf": [{"allOf": [same_hour, min_diff]}, {"allOf": [next_hour, min_wrap]}]}


# --------------------------------------------- reserved <= capacity (hidden)
def rescap(lo=50, hi=1200):
    if lo == hi:
        return {"properties": {"reserved": {"maximum": lo}}}
    mid = (lo + hi) // 2
    return {"if": {"properties": {"capacity": {"maximum": mid}}},
            "then": rescap(lo, mid), "else": rescap(mid + 1, hi)}


# ------------------------------------------------- distinct codes (hidden)
def distinct_codes():
    def has2(prefix):
        return {"contains": {"properties": {"code": {"pattern": "^" + prefix}}}, "minContains": 2}

    lvl1 = []
    for a in LETTERS:
        lvl2 = []
        for b in LETTERS:
            leaves = [{"contains": {"properties": {"code": {"const": a + b + c}}},
                       "minContains": 0, "maxContains": 1} for c in LETTERS]
            lvl2.append({"if": has2(a + b), "then": {"allOf": leaves}})
        lvl1.append({"if": has2(a), "then": {"allOf": lvl2}})
    return {"allOf": lvl1}


# ---------------------------------------- cancelled membership (hidden)
def cancelled_members():
    def has(prefix):
        return {"properties": {"cancelled": {"contains": {"pattern": "^" + prefix}}}}

    lvl1 = []
    for a in LETTERS:
        lvl2 = []
        for b in LETTERS:
            leaves = []
            for c in LETTERS:
                code = a + b + c
                leaves.append({
                    "if": {"properties": {"cancelled": {"contains": {"const": code}}}},
                    "then": {"properties": {"stops": {"contains": {"properties": {
                        "code": {"const": code},
                        "arr": {"type": "string"},
                        "dep": {"type": "string"}}}}}},
                })
            lvl2.append({"if": has(a + b), "then": {"allOf": leaves}})
        lvl1.append({"if": has(a), "then": {"allOf": lvl2}})
    return {"allOf": lvl1}


# ------------------------------------------------------- seed records
def hm(t):
    return "%02d:%02d" % divmod(t, 60)


def make_stops(rng, n, codes, start=None, end=None, dwell_pick=None, gap_pick=None):
    """A valid stops array of n stops."""
    while True:
        dw = [dwell_pick(i) if dwell_pick else rng.randint(0, 15) for i in range(n)]
        gp = [gap_pick(i) if gap_pick else rng.randint(1, 50) for i in range(n)]
        span = sum(gp[1:]) + sum(dw[1:n - 1])
        if start is None:
            t0 = rng.randint(0, max(0, 1439 - span))
        else:
            t0 = start
        if end is not None:
            # stretch the last gap so the last arrival is `end`
            last_arr = t0 + span
            gp[n - 1] += end - last_arr
            if gp[n - 1] < 1:
                continue
        t = t0
        out = []
        ok = True
        for i in range(n):
            if i == 0:
                arr, dep = None, t
            else:
                arr = t + gp[i]
                dep = None if i == n - 1 else arr + dw[i]
            if (arr is not None and arr > 1439) or (dep is not None and dep > 1439):
                ok = False
                break
            out.append({"code": codes[i],
                        "arr": None if arr is None else hm(arr),
                        "dep": None if dep is None else hm(dep),
                        "platform": rng.randint(1, 12)})
            t = dep if dep is not None else arr
        if ok:
            return out


def rand_codes(rng, n, near=False):
    codes = set()
    out = []
    while len(out) < n:
        if near and out and rng.random() < 0.5:
            c = out[-1][:2] + rng.choice(LETTERS)   # same two-letter prefix
        else:
            c = "".join(rng.choice(LETTERS) for _ in range(3))
        if c not in codes:
            codes.add(c)
            out.append(c)
    return out


def seeds():
    """Valid sample records, as (stops, capacity or None, options)."""
    rng = random.Random(20261207)
    out = []
    # (n, capacity or None, extras)
    plans = [
        (2, 50, {"res": "eq"}), (3, 1200, {"res": "eq"}), (24, None, {"notes200": True}),
        (4, None, {"near": True}), (5, 480, {}), (6, None, {"dw": 15}), (7, 51, {"dw": 0}),
        (24, 1199, {"gap": 1}), (8, None, {"start": 0}), (9, 600, {"end": 1439, "res": "eq"}),
        (2, None, {"start": 0, "end": 1439}), (12, 333, {"near": True, "notes200": True}),
        (3, None, {"dw": 15, "gap": 1}), (16, 1200, {}), (10, None, {"codes": ["AAA", "ZZZ"]}),
        (5, 50, {"near": True, "res": "zero"}), (20, None, {}), (4, 777, {"dw": 0, "gap": 1}),
        (6, None, {"notes200": True}), (11, 1000, {"start": 0, "end": 1439}), (3, None, {}),
        (13, 90, {"res": "eq"}), (22, None, {"near": True}), (2, 1200, {}),
    ]
    for n, cap, ex in plans:
        codes = rand_codes(rng, n, ex.get("near", False))
        if "codes" in ex:
            codes[0], codes[-1] = ex["codes"]
        dwp = (lambda i, v=ex["dw"]: v) if "dw" in ex else None
        gpp = (lambda i, v=ex["gap"]: v) if "gap" in ex else None
        if n == 24 and "gap" not in ex:
            gpp = lambda i: rng.randint(1, 30)
        stops = make_stops(rng, n, codes, ex.get("start"), ex.get("end"), dwp, gpp)
        out.append((stops, cap, ex))
    return out


def example_seeds(exdir):
    """One sample branch per contract example, so each example's mutants include
    reserved = capacity + 1 (the branch states reserved <= that example's capacity)."""
    import pathlib
    out = []
    for p in sorted(pathlib.Path(exdir).glob("*.json")):
        doc = json.loads(p.read_text())
        out.append((doc["stops"], doc["capacity"], {"typed": True}))
    return out


def seed_branch(stops, cap, opts):
    mids = [s["code"] for s in stops[1:-1]]
    props = {}
    if cap is None:
        props["reserved"] = {"maximum": 50}
    else:
        props["capacity"] = {"const": cap}
        if opts.get("res") == "eq":
            props["reserved"] = {"const": cap}
        elif opts.get("res") == "zero":
            props["reserved"] = {"const": 0}
        elif opts.get("typed"):
            props["reserved"] = {"type": "integer", "maximum": cap}
        else:
            props["reserved"] = {"maximum": cap}
    props["stops"] = {"const": stops}
    props["cancelled"] = {"items": {"enum": mids}} if mids else False
    if opts.get("notes200"):
        props["notes"] = {"minLength": 200}
    return {"properties": props}


# ------------------------------------------------------------- assemble
def build(with_seeds=True, approx=False, exdir=None):
    stops_visible = {
        "type": "array",
        "minItems": 2,
        "maxItems": 24,
        "items": stop_schema(),
        "anyOf": roles_by_length(),
    }
    cross_stops = {"properties": {"stops": {
        "items": {"if": {"properties": {"arr": {"type": "string"}, "dep": {"type": "string"}},
                         "required": ["arr", "dep"]},
                  "then": dwell()},
        "allOf": [later_than(k) for k in range(23)] + ([] if approx else [distinct_codes()]),
    }}}
    hidden = {"$comment": ("Cross-field rules: reserved <= capacity (3.6); dwell, strict order and "
                           "distinct codes of stops (3.7); cancelled codes are middle stops (3.8). "
                           "Written as finite enumerations over capacities, HH:MM digits and "
                           "three-letter codes."),
              "dependentSchemas": {
        "reserved": rescap(),
        "stops": cross_stops,
    }}
    if not approx:
        hidden["dependentSchemas"]["cancelled"] = cancelled_members()
    branches = []
    if with_seeds:
        branches = [seed_branch(*t) for t in example_seeds(exdir) + seeds()]
    branches.append(hidden)
    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "GEN-03 rail service record, version 1",
        "$comment": ("Every anyOf branch but the last is a redundant sample (a fixed valid stops "
                     "list, with reserved/cancelled limited so the branch implies the last one); "
                     "they only steer test-data generation. The last branch carries the "
                     "cross-field rules, so the accepted language is that of the last branch."),
        "type": "object",
        "required": ["service_id", "operator", "service_date", "capacity", "stops"],
        "additionalProperties": False,
        "properties": {
            "service_id": {"type": "string", "pattern": SID_RE, "minLength": 6, "maxLength": 6},
            "operator": {"type": "string", "enum": ["NORTHLINE", "COASTAL", "METRO"]},
            "service_date": {"type": "string", "pattern": DATE_RE, "minLength": 10, "maxLength": 10},
            "capacity": {"type": "integer", "minimum": 50, "maximum": 1200},
            "reserved": {"type": "integer", "minimum": 0, "maximum": 1200},
            "stops": stops_visible,
            "cancelled": {"type": "array", "minItems": 1, "maxItems": 22, "uniqueItems": True,
                          "items": CODE},
            "notes": {"type": "string", "maxLength": 200},
        },
        "anyOf": branches,
    }
    return schema


if __name__ == "__main__":
    out = sys.argv[1]
    import os
    exdir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(sys.argv[0]))), "examples")
    assert os.path.isdir(exdir), exdir
    s = build(with_seeds="--no-seeds" not in sys.argv, approx="--approx" in sys.argv, exdir=exdir)
    txt = json.dumps(s, separators=(",", ":"))
    open(out, "w").write(txt)
    print("wrote", out, len(txt), "bytes")
