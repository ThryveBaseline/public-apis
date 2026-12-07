"""GEN-03 rail service record, version 1: every contract-specific fact.

Two parts:
  1. RULES   - constants and check_record(), used by oracle.py.
  2. PROBES  - base records and the probe catalogue for the three METHOD
               layers, built with the generic helpers in families.py,
               emit.py and pairwise.py.
Re-pointing the tool at a similar contract means rewriting this file only.
"""
import datetime

from jsonstrict import Num, Obj as JObj
from emit import Raw, Obj, DELETE, from_py, get_in, set_in, edit, uesc, first_char, pad_ws
import emit
import families as fam
from families import A, R, P
import pairwise

CONTRACT = "GEN-03 rail service record v1"

# ===========================================================================
# 1. RULES
# ===========================================================================

MAX_BYTES = 32768          # 1.1
MAX_DEPTH = 64             # a valid record nests 3 deep; deeper is invalid anyway
REQUIRED = ("service_id", "operator", "service_date", "capacity", "stops")   # 3.1
OPTIONAL = ("reserved", "cancelled", "notes")
OPERATORS = ("NORTHLINE", "COASTAL", "METRO")                               # 3.3
DATE_LO, DATE_HI = (2025, 1, 1), (2030, 12, 31)                             # 3.4
CAP_LO, CAP_HI = 50, 1200                                                   # 3.5
STOPS_MIN, STOPS_MAX = 2, 24                                                # 3.7
STOP_KEYS = ("code", "arr", "dep", "platform")
PLAT_LO, PLAT_HI = 1, 12
DWELL_MAX = 15
NOTES_MAX = 200                                                             # 3.9

UPPER = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
DIGITS = frozenset("0123456789")


def _int_in(v, lo, hi):
    """2.4: a JSON number with no fraction and no exponent, within [lo, hi]."""
    return isinstance(v, Num) and v.is_int and lo <= v.int_value() <= hi


def _time(v):
    """Minutes after midnight for a valid HH:MM string, else None."""
    if not isinstance(v, str) or len(v) != 5 or v[2] != ":":
        return None
    hh, mm = v[:2], v[3:]
    if not all(c in DIGITS for c in hh + mm):
        return None
    h, m = int(hh), int(mm)
    if h > 23 or m > 59:
        return None
    return h * 60 + m


def _days_in_month(y, m):
    if m == 2:
        return 29 if (y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)) else 28
    return 30 if m in (4, 6, 9, 11) else 31


def _date_ok(v):
    if not isinstance(v, str) or len(v) != 10 or v[4] != "-" or v[7] != "-":
        return False
    ys, ms, ds = v[:4], v[5:7], v[8:]
    if not all(c in DIGITS for c in ys + ms + ds):
        return False
    y, m, d = int(ys), int(ms), int(ds)
    if not 1 <= m <= 12 or not 1 <= d <= _days_in_month(y, m):
        return False
    return DATE_LO <= (y, m, d) <= DATE_HI


def check_record(top):
    """Section 3 on a parsed document. Returns (ok, reason)."""
    if not isinstance(top, JObj):
        return False, "top-level value is not an object"
    m = top.map
    for k in REQUIRED:
        if k not in m:
            return False, "missing required member %s" % k
    for k in m:
        if k not in REQUIRED and k not in OPTIONAL:
            return False, "unknown member %r" % k

    sid = m["service_id"]
    if not (isinstance(sid, str) and len(sid) == 6 and all(c in UPPER for c in sid[:2])
            and all(c in DIGITS for c in sid[2:])):
        return False, "service_id"
    if not (isinstance(m["operator"], str) and m["operator"] in OPERATORS):
        return False, "operator"
    if not _date_ok(m["service_date"]):
        return False, "service_date"
    if not _int_in(m["capacity"], CAP_LO, CAP_HI):
        return False, "capacity"
    cap = m["capacity"].int_value()
    if "reserved" in m and not _int_in(m["reserved"], 0, cap):
        return False, "reserved"

    stops = m["stops"]
    if not isinstance(stops, list) or not STOPS_MIN <= len(stops) <= STOPS_MAX:
        return False, "stops count/type"
    codes, prev_dep, last = [], None, len(stops) - 1
    for i, s in enumerate(stops):
        if not isinstance(s, JObj) or sorted(s.map) != sorted(STOP_KEYS):
            return False, "stop %d members" % i
        code = s.map["code"]
        if not (isinstance(code, str) and len(code) == 3 and all(c in UPPER for c in code)):
            return False, "stop %d code" % i
        if not _int_in(s.map["platform"], PLAT_LO, PLAT_HI):
            return False, "stop %d platform" % i
        arr_v, dep_v = s.map["arr"], s.map["dep"]
        arr, dep = _time(arr_v), _time(dep_v)
        if i == 0:
            if arr_v is not None or dep is None:
                return False, "first stop roles"
        elif i == last:
            if arr is None or dep_v is not None:
                return False, "last stop roles"
        else:
            if arr is None or dep is None:
                return False, "stop %d times" % i
            if not arr <= dep or dep - arr > DWELL_MAX:
                return False, "stop %d dwell" % i
        if i > 0 and not arr > prev_dep:
            return False, "stop %d order" % i
        prev_dep = dep
        codes.append(code)
    if len(set(codes)) != len(codes):
        return False, "duplicate stop codes"

    if "cancelled" in m:
        c = m["cancelled"]
        if not isinstance(c, list) or not c:
            return False, "cancelled type/empty"
        middle = set(codes[1:-1])
        seen = set()
        for x in c:
            if not isinstance(x, str) or x in seen or x not in middle:
                return False, "cancelled entry %r" % (x,)
            seen.add(x)

    if "notes" in m:
        n = m["notes"]
        if not isinstance(n, str) or len(n) > NOTES_MAX:
            return False, "notes"
    return True, "valid"


# ===========================================================================
# 2. PROBES
# ===========================================================================

def render(doc, **kw):
    return emit.render(doc, **kw)


BASE = from_py({
    "service_id": "NR4417",
    "operator": "NORTHLINE",
    "service_date": "2026-03-14",
    "capacity": 480,
    "reserved": 48,
    "stops": [
        {"code": "LDS", "arr": None, "dep": "07:05", "platform": 4},
        {"code": "YRK", "arr": "07:31", "dep": "07:34", "platform": 2},
        {"code": "DAR", "arr": "08:02", "dep": "08:04", "platform": 1},
        {"code": "NCL", "arr": "08:36", "dep": "08:40", "platform": 3},
        {"code": "EDB", "arr": "10:12", "dep": None, "platform": 7},
    ],
    "cancelled": ["DAR"],
    "notes": "Bikes in coach C; quiet coach A.",
})

# AAA and ZZZ sit early so every generated list of 5+ stops holds both
# extremes of the letter range.
CODES = ["LDS", "YRK", "DAR", "NCL", "AAA", "ZZZ", "TRU", "BOD", "PLY", "EXD", "TAU",
         "HBF", "MKT", "UNI", "AIR", "PRT", "END", "KGX", "MAN", "LIV", "BHM", "BRI",
         "CDF", "GLC", "ABD", "INV"]


def hhmm(t):
    return "%02d:%02d" % divmod(t, 60)


def tminutes(s):
    return int(s[:2]) * 60 + int(s[3:])


def make_stops(n, start=300, dwell=2, gap=20, dwells=None, gaps=None, end=None,
               slack_at=1, platform=None):
    """n stops; gaps[i] is the run time into stop i, dwells[i] the dwell at
    middle stop i. With end set, the last arrival is forced to end by
    stretching gap slack_at."""
    dwells, gaps = dwells or {}, gaps or {}
    g = [0] + [gaps.get(i, gap) for i in range(1, n)]
    dw = [0] + [dwells.get(i, dwell) for i in range(1, n - 1)] + [0]
    if end is not None:
        slack = end - start - sum(g) - sum(dw)
        assert slack >= 0, (n, start, end)
        g[slack_at] += slack
    platform = platform or (lambda i: i % 12 + 1)
    t, stops = start, []
    for i in range(n):
        if i == 0:
            arr, dep = None, t
        else:
            t += g[i]
            arr = t
            if i == n - 1:
                dep = None
            else:
                t += dw[i]
                dep = t
        stops.append(Obj([("code", CODES[i]),
                          ("arr", None if arr is None else hhmm(arr)),
                          ("dep", None if dep is None else hhmm(dep)),
                          ("platform", platform(i))]))
    return stops


def with_stops(base, stops, cancelled=DELETE):
    def f(o):
        o["stops"] = stops
        if cancelled is DELETE:
            if "cancelled" in o:
                del o["cancelled"]
        else:
            o["cancelled"] = cancelled
    return edit(base, f)


def st(i, k):
    return ("stops", i, k)


# ---------------------------------------------------------------------------
# Layer 1: single deviations from BASE
# ---------------------------------------------------------------------------

def layer1():
    b = BASE
    nocan = set_in(b, ("cancelled",), DELETE)
    out = []
    out += fam.byte_family(b, render, MAX_BYTES, ("notes",), "1-bytes",
                           skip=("utf8-max-scalar",))
    out += fam.json_family(b, render, ("notes",), ("capacity",), ("reserved",),
                           "capacity", 2000, "1-json",
                           skip=("null", "leading-zero", "bad-escape", "raw-del-nel-ls"))
    out += fam.member_family(b, render, REQUIRED, OPTIONAL, "1-member")

    out += fam.values(b, render, ("service_id",), [
        ("AA0000", "AA0000", A, "lowest letters and digits"),
        ("ZZ9999", "ZZ9999", A, "highest letters and digits"),
        ("lower-0", "nR4417", R, "lower-case first letter"),
        ("lower-1", "Nr4417", R, "lower-case second letter"),
        ("digit-1", "N14417", R, "digit in the second letter position"),
        ("letter-2", "NRA417", R, "letter in the first digit position"),
        ("letter-5", "NR441A", R, "letter in the last digit position"),
        ("short", "NR441", R, "only three digits"),
        ("long", "NR44170", R, "five digits (valid prefix)"),
        ("newline", "NR4417\n", R, "valid id followed by a newline"),
        ("arabic-digits", "NR٤٤١٧", R, "Arabic-Indic digits (\\d matches them)"),
        ("number", 4417, R, "number instead of a string"),
    ], "1-sid")
    out += fam.enum_field(b, render, ("operator",), OPERATORS, "1-op")
    out += fam.date_field(b, render, ("service_date",), datetime.date(*DATE_LO),
                          datetime.date(*DATE_HI), "1-date")
    out += fam.int_field(b, render, ("capacity",), CAP_LO, CAP_HI, "1-cap",
                         ["below", "lo", "hi", "above", "float", "string", "overflow"])
    out += fam.int_field(b, render, ("reserved",), 0, 480, "1-res",
                         ["lo", "negzero", "hi", "above", "below", "bool", "string"])

    def sp(pid, doc, why, intent):
        out.append(P(pid, render(doc), why, intent))

    stop0 = get_in(b, ("stops", 0))
    sp("1-stops-empty", set_in(nocan, ("stops",), []), "stops is an empty array", R)
    sp("1-stops-one", set_in(nocan, ("stops",), [stop0]), "stops has 1 stop", R)
    sp("1-stops-object", set_in(nocan, ("stops",), stop0), "stops is a single object, not an array", R)
    sp("1-stop-array", set_in(b, ("stops", 3), ["NCL"]), "stop 3 is an array, not an object", R)
    sp("1-stop-null", set_in(b, ("stops", 3), None), "stop 3 is null", R)
    sp("1-stop-first-no-arr", set_in(b, st(0, "arr"), DELETE), "first stop has no 'arr' member", R)
    sp("1-stop-last-no-dep", set_in(b, st(4, "dep"), DELETE), "last stop has no 'dep' member", R)
    sp("1-stop-no-platform", set_in(b, st(3, "platform"), DELETE), "stop 3 has no 'platform'", R)
    sp("1-stop-extra", edit(b, lambda o: o["stops"][3].add("track", 1)),
       "stop 3 has an extra member 'track'", R)

    out += fam.values(b, render, st(1, "code"), [
        ("short", "YR", R, "two letters"),
        ("long", "YRKS", R, "four letters (valid prefix)"),
        ("lower-0", "yRK", R, "lower-case first letter"),
        ("lower-2", "YRk", R, "lower-case last letter"),
        ("newline", "YRK\n", R, "valid code followed by a newline"),
        ("number", 123, R, "number instead of a string"),
        ("array", ["YRK"], R, "code wrapped in an array (unhashable)"),
    ], "1-code")

    sp("1-time-0000", set_in(b, st(0, "dep"), "00:00"), "first departure 00:00", A)
    sp("1-time-2359", set_in(b, st(4, "arr"), "23:59"), "last arrival 23:59", A)
    sp("1-time-2400", set_in(b, st(4, "arr"), "24:00"), "last arrival 24:00 (hour 24)", R)
    sp("1-time-min60", set_in(b, st(2, "arr"), "07:60"),
       "arrival 07:60 (minute 60; as minutes it would still be in order)", R)
    sp("1-time-unpadded", set_in(b, st(0, "dep"), "7:05"), "time without leading zero", R)
    sp("1-time-dot", set_in(b, st(0, "dep"), "07.05"), "'.' instead of ':' in a time", R)
    sp("1-time-newline", set_in(b, st(0, "dep"), "07:05\n"), "time followed by a newline", R)
    sp("1-time-number", set_in(b, st(0, "dep"), 705), "time as a number", R)
    sp("1-time-letters", set_in(b, st(0, "dep"), "ab:cd"), "time with letters", R)

    sp("1-role-first-arr", set_in(b, st(0, "arr"), "07:00"), "first stop arr is a time", R)
    sp("1-role-first-dep-null", set_in(b, st(0, "dep"), None), "first stop dep is null", R)
    sp("1-role-last-dep", set_in(b, st(4, "dep"), "10:15"), "last stop dep is a time", R)
    sp("1-role-last-arr-null", set_in(b, st(4, "arr"), None), "last stop arr is null", R)
    sp("1-role-mid-arr-null", set_in(b, st(1, "arr"), None), "middle stop arr is null", R)
    sp("1-role-mid-dep-null", set_in(b, st(3, "dep"), None), "middle stop dep is null", R)

    def times(i, arr, dep):
        return edit(b, lambda o: (o["stops"][i].__setitem__("arr", arr),
                                  o["stops"][i].__setitem__("dep", dep)))
    sp("1-dwell-0", set_in(b, st(1, "dep"), "07:31"), "dwell 0 (arr == dep)", A)
    sp("1-dwell-15", set_in(b, st(1, "dep"), "07:46"), "dwell 15 minutes", A)
    sp("1-dwell-16", set_in(b, st(1, "dep"), "07:47"), "dwell 16 minutes", R)
    sp("1-dwell-neg", set_in(b, st(1, "dep"), "07:30"), "dep one minute before arr", R)
    sp("1-dwell-15-hour", times(2, "07:55", "08:10"), "dwell 15 across an hour boundary", A)
    sp("1-dwell-16-hour", times(2, "07:54", "08:10"), "dwell 16 across an hour boundary", R)
    sp("1-order-equal", times(2, "07:34", "07:40"), "arr equals previous dep", R)
    sp("1-order-plus1", times(2, "07:35", "07:40"), "arr one minute after previous dep", A)
    sp("1-order-before-dep", times(2, "07:33", "07:40"),
       "arr after previous arr but before previous dep", R)
    sp("1-order-midnight", set_in(b, st(4, "arr"), "00:10"),
       "last arrival 00:10 after 08:40 departure (would wrap midnight)", R)

    out += fam.int_field(b, render, st(1, "platform"), PLAT_LO, PLAT_HI, "1-plat",
                         ["below", "hi", "above", "float", "bool"])

    out += fam.values(b, render, ("cancelled",), [
        ("empty", [], R, "empty array"),
        ("all-middle", ["YRK", "DAR", "NCL"], A, "every middle stop"),
        ("first", ["LDS"], R, "code of the first stop"),
        ("last", ["EDB"], R, "code of the last stop"),
        ("unknown", ["XXX"], R, "code not in stops"),
        ("dup", ["DAR", "DAR"], R, "same code twice"),
        ("nested", [["DAR"]], R, "entry is an array (unhashable)"),
    ], "1-cancel")

    out += fam.text_len_field(b, render, ("notes",), NOTES_MAX, "1-notes")
    for p in out:
        p["layer"] = 1
    return out


# ---------------------------------------------------------------------------
# Layer 2: positions and sizes
# ---------------------------------------------------------------------------

def layer2():
    out = []
    L = with_stops(BASE, make_stops(24))                       # 24 stops, no cancelled
    Lc = with_stops(BASE, make_stops(24), CODES[1:23])         # + all 22 middles cancelled
    two = with_stops(BASE, make_stops(2))

    def sp(pid, doc, why, intent):
        out.append(P(pid, render(doc), why, intent, 2))

    sp("2-len-2", two, "2 stops (minimum), no cancelled", A)
    sp("2-len-3", with_stops(BASE, make_stops(3), [CODES[1]]), "3 stops, the middle one cancelled", A)
    sp("2-len-13", with_stops(BASE, make_stops(13)), "13 stops", A)
    sp("2-len-24", L, "24 stops (maximum)", A)
    sp("2-len-24-cancel-22", Lc, "24 stops with all 22 middle stops cancelled", A)
    sp("2-len-25", with_stops(BASE, make_stops(25)), "25 stops (one over)", R)

    for i in (0, 11, 23):
        sp("2-code-lower-%d" % i, set_in(L, st(i, "code"), CODES[i].lower()),
           "24 stops; stop %d code lower case" % i, R)
    for i in (0, 11, 23):
        sp("2-plat-13-%d" % i, set_in(L, st(i, "platform"), 13),
           "24 stops; stop %d platform 13" % i, R)
    sp("2-plat-0-last-of-2", set_in(two, st(1, "platform"), 0), "2 stops; last platform 0", R)

    def minute60(s):
        h, m = int(s[:2]), int(s[3:])
        return "%02d:%02d" % (h - 1, m + 60)
    for i, k in ((0, "dep"), (11, "arr"), (23, "arr")):
        v = get_in(L, st(i, k))
        sp("2-time-min-over-59-%d" % i, set_in(L, st(i, k), minute60(v)),
           "24 stops; stop %d %s %s written as %s (minute > 59)" % (i, k, v, minute60(v)), R)

    for i in (1, 11, 22):
        arr = tminutes(get_in(L, st(i, "arr")))
        sp("2-dwell-16-%d" % i, set_in(L, st(i, "dep"), hhmm(arr + 16)),
           "24 stops; dwell 16 at stop %d" % i, R)

    def order_eq(doc, k):
        def f(o):
            s = o["stops"]
            prev = s[k - 1]["dep"]
            s[k]["arr"] = prev
            if s[k]["dep"] is not None:
                s[k]["dep"] = hhmm(tminutes(prev) + 2)
        return edit(doc, f)
    for k in (1, 12, 23):
        sp("2-order-eq-%d" % k, order_eq(L, k), "24 stops; stop %d arr equals stop %d dep" % (k, k - 1), R)
    sp("2-order-eq-2stops", order_eq(two, 1), "2 stops; arr equals previous dep", R)

    sp("2-stop-last-no-platform", set_in(L, st(23, "platform"), DELETE),
       "24 stops; last stop has no platform", R)
    sp("2-stop-last-extra", edit(L, lambda o: o["stops"][23].add("track", 2)),
       "24 stops; last stop has an extra member", R)
    sp("2-stop-last-dup-key", edit(L, lambda o: o["stops"][23].add("code", CODES[23])),
       "24 stops; last stop repeats member 'code' with the same value", R)
    sp("2-stop-last-null", set_in(L, ("stops", 23), None), "24 stops; last stop is null", R)
    sp("2-role-20-arr-null", set_in(L, st(20, "arr"), None), "24 stops; stop 20 arr null", R)

    for i, j in ((0, 1), (0, 23), (22, 23), (5, 17), (11, 12), (2, 20)):
        sp("2-dup-code-%d-%d" % (i, j), set_in(L, st(j, "code"), CODES[i]),
           "24 stops; stops %d and %d share a code" % (i, j), R)
    sp("2-dup-code-2stops", set_in(two, st(1, "code"), CODES[0]), "2 stops with the same code", R)
    sp("2-dup-code-1-3", set_in(BASE, st(3, "code"), "YRK"), "5 stops; stops 1 and 3 share a code", R)
    sp("2-dup-code-escaped", set_in(BASE, st(3, "code"), Raw('"\\u0059RK"')),
       "5 stops; stop 3 code \\u0059RK decodes to stop 1's code", R)

    for k in (0, 11, 21):
        sp("2-cancel-first-at-%d" % k, set_in(Lc, ("cancelled", k), CODES[0]),
           "22 cancelled; entry %d is the first stop" % k, R)
    sp("2-cancel-last-appended", edit(Lc, lambda o: o["cancelled"].append(CODES[23])),
       "22 cancelled plus the last stop's code at the end", R)
    sp("2-cancel-dup-0-21", set_in(Lc, ("cancelled", 21), CODES[1]),
       "22 cancelled; entries 0 and 21 equal", R)
    sp("2-cancel-dup-20-21", set_in(Lc, ("cancelled", 21), CODES[21]),
       "22 cancelled; entries 20 and 21 equal", R)
    sp("2-cancel-unknown-21", set_in(Lc, ("cancelled", 21), "ZZZ"),
       "22 cancelled; entry 21 not a stop", R)
    sp("2-cancel-number-21", set_in(Lc, ("cancelled", 21), 123),
       "22 cancelled; entry 21 is a number", R)
    sp("2-cancel-reversed", set_in(Lc, ("cancelled",), CODES[1:23][::-1]),
       "22 cancelled in reverse route order", A)

    def spread(raw, size):
        """Pad to size bytes by indenting every line (whitespace between tokens)."""
        lines = raw.split(b"\n")
        need = size - len(raw)
        per, extra = divmod(need, len(lines) - 1)
        return lines[0] + b"".join(b"\n" + b" " * (per + (k < extra)) + ln
                                   for k, ln in enumerate(lines[1:]))
    out.append(P("2-size-max-interior", spread(render(L), MAX_BYTES),
                 "24 stops; whitespace between tokens brings it to exactly %d bytes" % MAX_BYTES, A, 2))
    out.append(P("2-size-over-interior", spread(render(L), MAX_BYTES + 1),
                 "24 stops; whitespace between tokens brings it to %d bytes" % (MAX_BYTES + 1), R, 2))

    bad = fam.inject(render, L, ("notes",), "ab", b"\xff", "cd")
    out.append(P("2-utf8-ff-deep", b"\n" * (32760 - len(bad)) + bad,
                 "24 stops after ~31 KB of leading newlines; notes holds byte FF", R, 2))
    good = render(L)
    out.append(P("2-lead-ws-deep", b"\n" * (32760 - len(good)) + good,
                 "24 stops after ~31 KB of leading newlines", A, 2))
    return out


# ---------------------------------------------------------------------------
# Layer 3: pairs of boundaries (generic covering design) + extras
# ---------------------------------------------------------------------------

V, X = True, False
FACTORS = [
    ("capacity", [("50", V), ("1200", V), ("1201", X)]),
    ("reserved", [("absent", V), ("0", V), ("=cap", V), ("cap+1", X)]),
    ("date", [("2025-01-01", V), ("2028-02-29", V), ("2030-12-31", V), ("2031-01-01", X)]),
    ("operator", [("NORTHLINE", V), ("COASTAL", V), ("METRO", V)]),
    ("service_id", [("AA0000", V), ("ZZ9999", V)]),
    ("stops", [("2", V), ("6", V), ("24", V), ("25", X)]),
    ("dwell", [("0", V), ("15", V), ("16", X)]),
    ("gap", [("1", V), ("30", V), ("0", X)]),
    ("span", [("from-06:00", V), ("00:00-23:59", V), ("to-24:00", X)]),
    ("platform", [("1", V), ("12", V), ("13", X)]),
    ("cancelled", [("absent", V), ("all-middle", V), ("+last", X)]),
    ("notes", [("absent", V), ("200", V), ("201", X)]),
    ("layout", [("compact", V), ("32768B", V), ("32769B", X)]),
    ("order", [("canonical", V), ("reversed", V)]),
    ("escapes", [("plain", V), ("escaped", V)]),
]


def forbid(row):
    if row.get("stops") == "2":
        if row.get("dwell") in ("15", "16") or row.get("cancelled") == "all-middle":
            return True
        if row.get("gap") == "0" and "span" in row and row["span"] != "from-06:00":
            return True
    return False


NOTE_CYCLE = ["a", "é", "€", "\U0001f600", "\n"]


def notes_raw(count):
    """JSON string of `count` code points mixing 1-4 byte characters,
    raw characters, short escapes and \\u escapes (incl. surrogate pairs)."""
    parts = []
    for i in range(count):
        ch = NOTE_CYCLE[i % len(NOTE_CYCLE)]
        if ch == "\n":
            parts.append("\\n")
        elif i % 7 == 3:
            parts.append(uesc(ch)[1:-1])
        else:
            parts.append(ch)
    return Raw('"' + "".join(parts) + '"')


def render_row(row):
    cap = int(row["capacity"])
    n = int(row["stops"])
    mid = n - 2 if n >= 3 else n - 1
    dwell = {"0": 0, "15": 15, "16": 3}[row["dwell"]]
    dwells = {n - 2: 16} if row["dwell"] == "16" else {}
    gap = {"1": 1, "30": 30, "0": 10}[row["gap"]]
    gi = n - 2 if n >= 3 else 1
    gaps = {gi: 0} if row["gap"] == "0" else {}
    start, end = {"from-06:00": (360, None), "00:00-23:59": (0, 1439),
                  "to-24:00": (360, 1440)}[row["span"]]
    slack_at = n - 1 if (row["gap"] == "0" and gi == 1) else 1
    plat = {"1": 1, "12": 12, "13": None}[row["platform"]]
    platform = (lambda i: plat) if plat else (lambda i: 13 if i == mid else 5)
    stops = make_stops(n, start, dwell, gap, dwells, gaps, end, slack_at, platform)
    codes = CODES[:n]

    rec = Obj()
    rec["service_id"] = row["service_id"]
    rec["operator"] = row["operator"]
    rec["service_date"] = row["date"]
    rec["capacity"] = cap
    if row["reserved"] != "absent":
        rec["reserved"] = {"0": 0, "=cap": cap, "cap+1": cap + 1}[row["reserved"]]
    rec["stops"] = stops
    if row["cancelled"] == "all-middle":
        rec["cancelled"] = codes[1:-1]
    elif row["cancelled"] == "+last":
        rec["cancelled"] = codes[1:-1] + [codes[-1]]
    if row["notes"] != "absent":
        rec["notes"] = notes_raw(int(row["notes"]))

    kw = {"reverse": row["order"] == "reversed"}
    if row["escapes"] == "escaped":
        kw["enc"] = lambda s: uesc(s, first_char, upper=True)
        kw["kenc"] = lambda s: uesc(s, first_char)
    if row["layout"] == "compact":
        return render(rec, indent=None, **kw)
    size = MAX_BYTES if row["layout"] == "32768B" else MAX_BYTES + 1
    return pad_ws(render(rec, indent=2, **kw), size, lead=b"\r\n\t ")


def layer3():
    rows, dropped = pairwise.cover(FACTORS, forbid, seed=3)
    assert not dropped, dropped
    out, nv, nx = [], 0, {}
    for row in rows:
        bad = pairwise.invalid_factor(row, FACTORS)
        desc = " ".join("%s=%s" % (f, row[f]) for f, _ in FACTORS)
        if bad is None:
            nv += 1
            pid, why, intent = "3-ok-%02d" % nv, "valid extremes together: " + desc, A
        else:
            nx[bad] = nx.get(bad, 0) + 1
            pid = "3-x-%s-%d" % (bad, nx[bad])
            why, intent = "violation %s=%s with: %s" % (bad, row[bad], desc), R
        out.append(P(pid, render_row(row), why, intent, 3))

    def extra(pid, doc, why, intent):
        out.append(P(pid, render(doc), why, intent, 3))
    extra("3-res-99-cap-100", edit(BASE, lambda o: (o.__setitem__("capacity", 100),
                                                   o.__setitem__("reserved", 99))),
          "reserved 99 <= capacity 100 (fails if compared as text)", A)
    extra("3-res-100-cap-99", edit(BASE, lambda o: (o.__setitem__("capacity", 99),
                                                   o.__setitem__("reserved", 100))),
          "reserved 100 > capacity 99", R)
    return out


def all_probes():
    return layer1() + layer2() + layer3()
