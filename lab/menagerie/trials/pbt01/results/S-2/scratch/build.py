"""Builds ARM/schema.json for the GEN-03 contract (draft 2020-12, standard keywords only).

Layout of the generated schema:

  properties / required / additionalProperties
      Exact per-member rules (3.1-3.5, 3.9, array-level parts of 3.7 and 3.8).
      Some members carry an anyOf whose branches only partition the member's
      value set (exact union); it biases generation towards boundary values.
      properties.stops also carries enums of fixed, valid timetables: the
      sound but too-strict approximation of the cross-stop rules (codes
      distinct, arr > previous dep), which JSON Schema cannot state in general.
      properties.cancelled limits codes to a small pool (too strict).
  dependentSchemas (keyed by members, so they apply whenever the member exists)
      reserved:  exact 3.6, reserved <= capacity (if/then/else tree on capacity)
      stops:     exact per-stop rules of 3.7 (shape, code, times, platform,
                 first/middle/last roles, dwell 0..15 via a tree on arr)
      cancelled: each pooled code in cancelled is the code of a middle stop
  allOf[0]   {"if": W, "then": W}: a logical no-op that restates the rules
             above (minus the dwell tree) where a schema-walking mutator sees them.
"""
import json
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from ref import check_obj  # noqa: E402

ARM = pathlib.Path(__file__).resolve().parent.parent
OUT = ARM / "schema.json"


# ---------------------------------------------------------------- regex helpers
def fmt(t):
    return "%02d:%02d" % divmod(t, 60)


def tm(s):
    h, m = s.split(":")
    return int(h) * 60 + int(m)


def _units(a, b):
    if a == b:
        return str(a)
    if a == 0 and b == 9:
        return "[0-9]"
    return "[%d-%d]" % (a, b)


def two_digit(lo, hi):
    """Alternatives matching the two-digit strings lo..hi (0 <= lo <= hi <= 99)."""
    tl, ul = divmod(lo, 10)
    th, uh = divmod(hi, 10)
    if tl == th:
        return ["%d%s" % (tl, _units(ul, uh))]
    out = []
    if ul > 0:
        out.append("%d%s" % (tl, _units(ul, 9)))
        tl += 1
    end_full = th if uh == 9 else th - 1
    if tl <= end_full:
        out.append("%s[0-9]" % _units(tl, end_full))
    if uh < 9:
        out.append("%d%s" % (th, _units(0, uh)))
    return out


def alt(xs):
    return xs[0] if len(xs) == 1 else "(?:%s)" % "|".join(xs)


def time_range_re(lo, hi):
    """Regex matching exactly the HH:MM strings for minutes lo..hi of the day."""
    parts = []
    h0, h1 = lo // 60, hi // 60
    full = []
    for h in range(h0, h1 + 1):
        ms = lo % 60 if h == h0 else 0
        me = hi % 60 if h == h1 else 59
        if ms == 0 and me == 59:
            full.append(h)
            continue
        parts.append("%02d:%s" % (h, alt(two_digit(ms, me))))
    # contiguous runs of full hours
    runs, i = [], 0
    while i < len(full):
        j = i
        while j + 1 < len(full) and full[j + 1] == full[j] + 1:
            j += 1
        runs.append((full[i], full[j]))
        i = j + 1
    for a, b in runs:
        parts.append("%s:[0-5][0-9]" % alt(two_digit(a, b)))
    return "^%s$" % alt(parts)


# ---------------------------------------------------------------- base pieces
CODE_RE = "^[A-Z]{3}$"
TIME_RE = "^(?:[01][0-9]|2[0-3]):[0-5][0-9]$"
DATE_RE = ("^(?:20(?:2[5-9]|30)-(?:(?:0[13578]|1[02])-(?:0[1-9]|[12][0-9]|3[01])"
           "|(?:0[469]|11)-(?:0[1-9]|[12][0-9]|30)|02-(?:0[1-9]|1[0-9]|2[0-8]))"
           "|2028-02-29)$")


def code(pattern=CODE_RE):
    return {"type": "string", "minLength": 3, "maxLength": 3, "pattern": pattern}


def time_s(pattern=TIME_RE):
    return {"type": "string", "minLength": 5, "maxLength": 5, "pattern": pattern}


NULL = {"type": "null"}
PLATFORM = {"type": "integer", "minimum": 1, "maximum": 12}
STOP_KEYS = ["code", "arr", "dep", "platform"]


def stop(arr, dep, code_s=None, extra=None):
    s = {"type": "object", "required": list(STOP_KEYS), "additionalProperties": False,
         "properties": {"code": code_s or code(), "arr": arr, "dep": dep,
                        "platform": PLATFORM}}
    if extra:
        s.update(extra)
    return s


# exact dwell: arr <= dep <= arr + 15 (no midnight crossing), one leaf per arr minute
def dwell_tree(lo=0, hi=1439):
    if lo == hi:
        return {"properties": {"dep": {"pattern": time_range_re(lo, min(lo + 15, 1439))}}}
    mid = (lo + hi) // 2
    return {"if": {"properties": {"arr": {"pattern": time_range_re(lo, mid)}}},
            "then": dwell_tree(lo, mid), "else": dwell_tree(mid + 1, hi)}


# exact reserved <= capacity, one leaf per capacity value
def cap_tree(lo=50, hi=1200):
    if lo == hi:
        return {"properties": {"reserved": {"maximum": lo}}}
    mid = (lo + hi) // 2
    return {"if": {"properties": {"capacity": {"maximum": mid}}},
            "then": cap_tree(lo, mid), "else": cap_tree(mid + 1, hi)}


DEP_NULL = {"properties": {"dep": {"type": "null"}}}


def last_chain(n=2):
    """The last element of a stops array of length n (2..24) has dep null."""
    then = {"prefixItems": [True] * (n - 1) + [DEP_NULL]}
    if n == 24:
        return then
    return {"if": {"maxItems": n}, "then": then, "else": last_chain(n + 1)}


BOTH_TIMES = {"properties": {"arr": {"type": "string"}, "dep": {"type": "string"}},
              "required": ["arr", "dep"]}


def stops_rules(full):
    """Exact per-stop rules of 3.7. full=False gives the walker-only view: no
    length keywords on code/time strings and no dwell tree."""
    c = code() if full else {"type": "string", "pattern": CODE_RE}
    t = time_s() if full else {"type": "string", "pattern": TIME_RE}
    rules = {
        "prefixItems": [stop(NULL, t, code_s=c)],
        "items": {"if": DEP_NULL, "then": stop(t, NULL, code_s=c),
                  "else": stop(t, t, code_s=c)},
        "contains": DEP_NULL,
        "maxContains": 1,
        "allOf": [last_chain()],
    }
    if full:  # dwell, checked after every stop's shape: stops with two times are middle stops
        rules["allOf"].append({"items": {"if": BOTH_TIMES, "then": dwell_tree()}})
    return rules


# ---------------------------------------------------------------- scenarios


# ---------------------------------------------------------------- cancelled pool
POOL = ["CXA", "CXB", "CXC", "CXD", "CXE"]


def mid_with(x):
    """A stop with code x whose arr and dep are both times, i.e. a middle stop."""
    return {"type": "object", "required": ["code", "arr", "dep"],
            "properties": {"code": {"const": x}, "arr": {"type": "string"},
                           "dep": {"type": "string"}}}


def cancel_binding():
    return {"allOf": [
        {"if": {"properties": {"cancelled": {"contains": {"const": x}}}},
         "then": {"properties": {"stops": {"contains": mid_with(x)}}}}
        for x in POOL]}


# ---------------------------------------------------------------- fixed timetables
def stop_obj(c, a, d, p):
    return {"code": c, "arr": None if a is None else fmt(a),
            "dep": None if d is None else fmt(d), "platform": p}


LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def timetable(rng, n, start, codes=None, dwells=None, gaps=None, plats=None, end=None):
    """A valid stops list of n stops starting at minute `start` (ending at `end`)."""
    for _ in range(10000):
        if codes is None:
            cs = set()
            while len(cs) < n:
                c = "".join(rng.choice(LETTERS) for _ in range(3))
                if c not in POOL:
                    cs.add(c)
            cl = sorted(cs)
            rng.shuffle(cl)
            # put pool codes on middle stops so cancelled lists can be drawn
            k = min(len(POOL), n - 2)
            if k > 0:
                for x, i in zip(rng.sample(POOL, k), rng.sample(range(1, n - 1), k)):
                    cl[i] = x
        else:
            cl = list(codes)
        ds = list(dwells) if dwells else [rng.choice([0, 1, 2, 3, 5, 8, 15]) for _ in range(n - 2)]
        if gaps is None:
            rem = end - start - sum(ds)
            if rem < n - 1:
                continue
            cuts = sorted(rng.sample(range(1, rem), n - 2)) if n > 2 else []
            pts = [0] + cuts + [rem]
            gs = [pts[i + 1] - pts[i] for i in range(n - 1)]
        else:
            gs = list(gaps)
        ps = list(plats) if plats else [rng.randint(1, 12) for _ in range(n)]
        t = start
        out = [stop_obj(cl[0], None, t, ps[0])]
        for i in range(1, n - 1):
            a = t + gs[i - 1]
            t = a + ds[i - 1]
            out.append(stop_obj(cl[i], a, t, ps[i]))
        a = t + gs[n - 2]
        out.append(stop_obj(cl[n - 1], a, None, ps[n - 1]))
        if a <= 1439 and min(gs) >= 1:
            return out
    raise RuntimeError("could not build timetable")


def timetables(examples):
    rng = random.Random(20260307)
    tts = [ex["stops"] for ex in examples]
    tts.append(timetable(rng, 2, 0, codes=["AAA", "ZZZ"], gaps=[1439], plats=[1, 12]))
    tts.append(timetable(rng, 2, 1438, codes=["QXZ", "QXY"], gaps=[1], plats=[12, 1]))
    tts.append(timetable(rng, 3, 0, codes=["KAA", "CXA", "KAC"], dwells=[15], gaps=[1, 1],
                         plats=[1, 12, 6]))
    tts.append(timetable(rng, 3, 1400, codes=["WIG", "CXB", "WAR"], dwells=[0], gaps=[20, 19],
                         plats=[3, 3, 3]))
    # 24 stops over the whole day: 1-minute gaps, dwells of 0 and 15
    d24 = [0, 15] * 11
    g24 = [1] * 6 + [80] * 13 + [1, 1, 1]
    g24.append(1439 - sum(d24) - sum(g24))
    tts.append(timetable(rng, 24, 0, dwells=d24, gaps=g24,
                         plats=[1 + (i % 12) for i in range(24)]))
    # 24 stops packed into 67 minutes
    tts.append(timetable(rng, 24, 600, dwells=[2] * 22, gaps=[1] * 23))
    tts.append(timetable(rng, 24, 300, plats=[12] * 24, end=1300))
    # random timetables: every length 2..24 several times, random windows,
    # dwells from 0..15 (0 and 15 often), gaps from 1 minute up; shuffled so
    # that lengths are mixed along the list
    fixed = len(tts)
    for rep in range(4):
        for n in range(2, 25):
            if rep == 3 and n not in (2, 3, 4, 23, 24):
                continue
            s = rng.randint(0, 1439 - n * 5)
            e = rng.randint(min(1439, s + n * 18), 1439)
            if rep == 1 and n % 2:
                s = 0
            if rep == 1 and not n % 2:
                e = 1439
            if rep == 2:  # tight: 1-minute gaps where possible
                s = rng.randint(0, 1439 - (n - 1) - 15 * (n - 2))
                tts.append(timetable(rng, n, s, gaps=[1] * (n - 1),
                                     dwells=[rng.choice([0, 15, 7]) for _ in range(n - 2)]))
                continue
            tts.append(timetable(rng, n, s, end=e))
    rest = tts[fixed:]
    rng.shuffle(rest)
    return tts[:fixed] + rest


# ---------------------------------------------------------------- the schema
def build():
    examples = [json.loads(p.read_text()) for p in sorted((ARM / "examples").glob("*.json"))]
    tts = timetables(examples)
    for st in tts:  # every fixed timetable must be valid under the contract
        doc = {"service_id": "AA0000", "operator": "METRO", "service_date": "2026-01-01",
               "capacity": 100, "stops": st}
        assert check_obj(doc) is None, (check_obj(doc), st)

    # one enum per length band, so a generator that favours early enum values
    # (shortest first) still spreads its picks across lengths
    band_edges = [(2, 2), (3, 3), (4, 5), (6, 8), (9, 12), (13, 18), (19, 24)]
    bands = [{"enum": [t for t in tts if lo <= len(t) <= hi]} for lo, hi in band_edges]
    assert sum(len(b["enum"]) for b in bands) == len(tts)
    dates = ["2025-01-01", "2030-12-31", "2028-02-29", "2028-02-28", "2028-03-01",
             "2025-12-31", "2026-01-01", "2030-01-01", "2029-02-28", "2027-04-30"]
    walk_view = {"allOf": [cap_tree(), {"properties": {"stops": stops_rules(False)}}]}
    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "urn:gen-03:rail-service-record:v1",
        "title": "GEN-03 rail service record, version 1",
        "$comment": ("Exact rules: properties + dependentSchemas. Too strict on purpose: "
                     "properties.stops.anyOf (enums of fixed, valid timetables) and "
                     "the cancelled code pool. allOf[0] is a no-op restatement. See GAPS.md."),
        "type": "object",
        "required": ["service_id", "operator", "service_date", "capacity", "stops"],
        "additionalProperties": False,
        "dependentSchemas": {
            "reserved": cap_tree(),
            "cancelled": cancel_binding(),
            "stops": {"properties": {"stops": stops_rules(full=True)}},
        },
        "properties": {
            "service_id": {"type": "string", "minLength": 6, "maxLength": 6,
                           "pattern": "^[A-Z]{2}[0-9]{4}$"},
            "operator": {"type": "string", "enum": ["NORTHLINE", "COASTAL", "METRO"]},
            "service_date": {"type": "string", "minLength": 10, "maxLength": 10,
                             "anyOf": [{"enum": dates}, {"pattern": DATE_RE}]},
            "capacity": {"type": "integer", "minimum": 50, "maximum": 1200,
                         "anyOf": [{"enum": [50, 1200]}, {"minimum": 51, "maximum": 1199}]},
            "reserved": {"type": "integer", "minimum": 0, "maximum": 1200,
                         "anyOf": [{"enum": [0, 50, 1200]}, {"minimum": 1, "maximum": 49},
                                   {"minimum": 51, "maximum": 1199}]},
            "stops": {"type": "array", "anyOf": bands, "minItems": 2, "maxItems": 24},
            "cancelled": {"type": "array", "minItems": 1, "maxItems": 22, "uniqueItems": True,
                          "items": dict(code(), enum=POOL)},
            "notes": {"type": "string", "maxLength": 200,
                      "anyOf": [{"maxLength": 40}, {"minLength": 41, "maxLength": 189},
                                {"minLength": 190}]},
        },
        "allOf": [{"if": walk_view, "then": walk_view}],
    }
    OUT.write_text(json.dumps(schema, separators=(",", ":")) + "\n")
    print("wrote", OUT, OUT.stat().st_size, "bytes;", len(tts), "timetables")


if __name__ == "__main__":
    build()
