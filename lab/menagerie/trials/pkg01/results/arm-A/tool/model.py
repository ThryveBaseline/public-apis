"""Contract model for GEN-03 (rail service record, version 1).

Everything specific to this contract lives here:
  * the facts and the semantic checker `validate(doc)` used by oracle.py
    (doc is the output of strictjson.loads: dict/list/str/bool/None/Number);
  * the probe plan `build_probes(kit, ps)` used by generate.py, written in
    terms of the generic kit (probekit.py), which is passed in so that this
    module imports nothing from the tool.
"""
import copy

# ===================================================================== facts

MAX_BYTES = 32768
FORBID_BOM = True
BUDGET = 250

REQUIRED = ("service_id", "operator", "service_date", "capacity", "stops")
OPTIONAL = ("reserved", "cancelled", "notes")
OPERATORS = ("NORTHLINE", "COASTAL", "METRO")
DATE_MIN, DATE_MAX = (2025, 1, 1), (2030, 12, 31)
CAP_MIN, CAP_MAX = 50, 1200
STOPS_MIN, STOPS_MAX = 2, 24
STOP_MEMBERS = ("code", "arr", "dep", "platform")
PLAT_MIN, PLAT_MAX = 1, 12
DWELL_MAX = 15
NOTES_MAX = 200


def _int(v):
    """Value of a JSON integer (number token without fraction/exponent), else None."""
    if getattr(type(v), "json_number", False) is True and v.is_integer_syntax:
        return v.int_value()
    return None


def _up(c):
    return "A" <= c <= "Z"


def _dig(c):
    return "0" <= c <= "9"


def _leap(y):
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)


_DIM = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)


def _date_ok(s):
    if not isinstance(s, str) or len(s) != 10 or s[4] != "-" or s[7] != "-":
        return False
    if not all(_dig(s[i]) for i in (0, 1, 2, 3, 5, 6, 8, 9)):
        return False
    y, m, d = int(s[0:4]), int(s[5:7]), int(s[8:10])
    if not 1 <= m <= 12:
        return False
    dim = 29 if (m == 2 and _leap(y)) else _DIM[m - 1]
    if not 1 <= d <= dim:
        return False
    return DATE_MIN <= (y, m, d) <= DATE_MAX


def _time(v):
    """Minutes after midnight for a valid HH:MM string, else None."""
    if not isinstance(v, str) or len(v) != 5 or v[2] != ":":
        return None
    if not all(_dig(v[i]) for i in (0, 1, 3, 4)):
        return None
    h, m = int(v[0:2]), int(v[3:5])
    if h > 23 or m > 59:
        return None
    return h * 60 + m


def validate(doc):
    if not isinstance(doc, dict):
        return False
    for k in REQUIRED:
        if k not in doc:
            return False
    for k in doc:
        if k not in REQUIRED and k not in OPTIONAL:
            return False
    sid = doc["service_id"]
    if not (isinstance(sid, str) and len(sid) == 6
            and all(_up(c) for c in sid[:2]) and all(_dig(c) for c in sid[2:])):
        return False
    op = doc["operator"]
    if not (isinstance(op, str) and op in OPERATORS):
        return False
    if not _date_ok(doc["service_date"]):
        return False
    cap = _int(doc["capacity"])
    if cap is None or not CAP_MIN <= cap <= CAP_MAX:
        return False
    if "reserved" in doc:
        r = _int(doc["reserved"])
        if r is None or not 0 <= r <= cap:
            return False
    stops = doc["stops"]
    if not isinstance(stops, list) or not STOPS_MIN <= len(stops) <= STOPS_MAX:
        return False
    n = len(stops)
    codes = []
    prev_dep = None
    for i, st in enumerate(stops):
        if not isinstance(st, dict) or len(st) != len(STOP_MEMBERS):
            return False
        if any(k not in st for k in STOP_MEMBERS):
            return False
        code = st["code"]
        if not (isinstance(code, str) and len(code) == 3 and all(_up(c) for c in code)):
            return False
        if code in codes:
            return False
        codes.append(code)
        p = _int(st["platform"])
        if p is None or not PLAT_MIN <= p <= PLAT_MAX:
            return False
        a_raw, d_raw = st["arr"], st["dep"]
        a = None if a_raw is None else _time(a_raw)
        d = None if d_raw is None else _time(d_raw)
        if (a_raw is not None and a is None) or (d_raw is not None and d is None):
            return False
        if i == 0:
            if a_raw is not None or d is None:
                return False
        elif i == n - 1:
            if a is None or d_raw is not None:
                return False
        else:
            if a is None or d is None or a > d or d - a > DWELL_MAX:
                return False
        if i > 0 and not a > prev_dep:
            return False
        prev_dep = d
    if "cancelled" in doc:
        c = doc["cancelled"]
        if not isinstance(c, list) or not c:
            return False
        mids = codes[1:-1]
        seen = []
        for x in c:
            if not isinstance(x, str) or x not in mids or x in seen:
                return False
            seen.append(x)
    if "notes" in doc:
        s = doc["notes"]
        if not isinstance(s, str) or len(s) > NOTES_MAX:
            return False
    return True


# ===================================================================== records

BASE = {  # examples/valid-1.json
    "service_id": "NR4417", "operator": "NORTHLINE", "service_date": "2026-03-14",
    "capacity": 480, "reserved": 312,
    "stops": [
        {"code": "LDS", "arr": None, "dep": "07:05", "platform": 4},
        {"code": "YRK", "arr": "07:31", "dep": "07:34", "platform": 2},
        {"code": "DAR", "arr": "08:02", "dep": "08:04", "platform": 1},
        {"code": "NCL", "arr": "08:36", "dep": "08:40", "platform": 3},
        {"code": "EDB", "arr": "10:12", "dep": None, "platform": 7},
    ],
}

CODES_PLAIN = ["LDS", "YRK", "DAR", "NCL", "EDB", "PNZ", "TRU", "BOD", "PLY", "EXD",
               "TAU", "HBF", "MKT", "UNI", "AIR", "PRT", "KGX", "PBO", "DON", "WKF",
               "SHF", "DBY", "BHM", "MAN", "GLC"]
CODES_EDGE_MID = ["NAN", "INF", "NUL", "ABZ", "ZYA", "QQQ", "AZA", "ZAZ", "MMM", "BAA",
                  "ZZY", "AAB", "XYZ", "JKL", "OOO", "III", "LLL", "EEE", "UUU", "WWW",
                  "HHH", "KKK", "VVV"]
PLAT_MIXED = [4, 2, 1, 3, 7, 12, 9, 11, 5, 6, 8, 10]
TIMINGS = {  # first dep, gap before each arrival, dwell, fixed last arrival
    "normal": (425, 25, 3, None),
    "edge": (0, 40, 15, 1439),     # 00:00 ... 23:59, every dwell at the maximum
    "tight": (360, 1, 15, None),   # 1-minute gaps, maximum dwells
    "zero": (720, 1, 0, None),     # 1-minute gaps, zero dwells
}
NOTES_ASCII = ('Bikes in coach C; quiet coach A. "Reserve" \\ early. ' * 10)[:NOTES_MAX]
_WIDE = "\u00e9\u20ac\U0001F686\u2028\ufeff\U0010FFFF\u4e2d\u00df\u0085\uffff"
NOTES_WIDE = (_WIDE * 40)[:NOTES_MAX]


def hm(t):
    return None if t is None else "%02d:%02d" % divmod(t, 60)


def codes_for(kind, n):
    if kind == "plain":
        return CODES_PLAIN[:n]
    if n == 1:
        return ["AAA"]
    return ["AAA"] + CODES_EDGE_MID[:n - 2] + ["ZZZ"]


def schedule(n, timing, dwells=None, gaps=None):
    start, gap, dwell, last = TIMINGS[timing]
    dwells, gaps = dwells or {}, gaps or {}
    out = [(None, start)]
    t = start
    for k in range(1, n):
        arr = t + gaps.get(k, gap)
        if k == n - 1:
            if last is not None and k not in gaps:
                arr = last
            out.append((arr, None))
        else:
            dep = arr + dwells.get(k, dwell)
            out.append((arr, dep))
            t = dep
    return out


def plat_for(kind, i):
    if kind == "one":
        return 1
    if kind == "twelve":
        return 12
    return PLAT_MIXED[i % len(PLAT_MIXED)]


NORMAL = {"sid": "NR4417", "op": "NORTHLINE", "date": "2026-03-14", "cap": 480,
          "res": 312, "n": 5, "timing": "normal", "plat": "mixed", "canc": "absent",
          "notes": "absent", "codes": "plain", "style": "pretty", "pad": "none"}


def make_record(p):
    """Build a record (dict) from parameters; p may carry 'dwells', 'gaps',
    'cap_raw' and 'post' (list of functions applied to the built record)."""
    n = p["n"]
    codes = codes_for(p["codes"], n)
    times = schedule(n, p["timing"], p.get("dwells"), p.get("gaps"))
    stops = [{"code": codes[i], "arr": hm(times[i][0]), "dep": hm(times[i][1]),
              "platform": plat_for(p["plat"], i)} for i in range(n)]
    cap = p["cap"]
    rec = {"service_id": p["sid"], "operator": p["op"], "service_date": p["date"],
           "capacity": p.get("cap_raw", cap)}
    res = p["res"]
    if res != "absent":
        rec["reserved"] = 0 if res == "zero" else cap if res == "full" else res
    rec["stops"] = stops
    canc = p["canc"]
    if canc == "one":
        rec["cancelled"] = [codes[n // 2]]
    elif canc == "all":
        rec["cancelled"] = codes[1:n - 1]
    elif isinstance(canc, list):
        rec["cancelled"] = canc
    notes = p["notes"]
    if notes != "absent":
        rec["notes"] = {"empty": "", "max_ascii": NOTES_ASCII,
                        "max_wide": NOTES_WIDE}.get(notes, notes)
    for f in p.get("post", ()):
        f(rec)
    return rec


def _raw_fix(kit, rec):
    """Replace ("RAW", text) placeholders with kit.Raw (keeps this module kit-free)."""
    if isinstance(rec, dict):
        for k, v in rec.items():
            rec[k] = _raw_fix(kit, v)
    elif isinstance(rec, list):
        for i, v in enumerate(rec):
            rec[i] = _raw_fix(kit, v)
    elif isinstance(rec, tuple) and len(rec) == 2 and rec[0] == "RAW":
        return kit.Raw(rec[1])
    return rec


def render_params(kit, p):
    data = kit.encode(_raw_fix(kit, make_record(p)), p.get("style", "pretty"))
    if p.get("pad", "none") == "max":
        data = kit.pad(data, MAX_BYTES, "inner")
    elif p.get("pad") == "over":
        data = kit.pad(data, MAX_BYTES + 1, "end")
    return data


# ===================================================================== probes

def build_probes(kit, ps):
    _layer1(kit, ps)
    _layer2(kit, ps)
    _layer3(kit, ps)


def _layer1(kit, ps):
    """Single deviations from examples/valid-1.json (or valid-1 plus notes)."""
    Raw, Obj = kit.Raw, kit.Obj

    def A(pid, data, why, prio=2, style="pretty"):
        ps.add("L1-" + pid, data, why, 1, "A", prio, style)

    def R(pid, data, why, prio=2, style="pretty"):
        ps.add("L1-" + pid, data, why, 1, "R", prio, style)

    B = copy.deepcopy(BASE)
    BN = copy.deepcopy(BASE)
    BN["notes"] = "Quiet coach A."
    BNR = kit.without(B, ("reserved",))
    m = lambda path, v, src=B: kit.mutated(src, path, v)
    items = list(B.items())

    def stops_with(*edits):
        r = copy.deepcopy(B)
        for k, key, v in edits:
            r["stops"][k][key] = v
        return r

    # 1.x and 2.1: byte layer and JSON syntax (generic family)
    kit.json_syntax_family(ps, BN, ("notes",), layer=1, max_bytes=MAX_BYTES, prefix="L1-")

    # 2.2 duplicate names
    R("dup-same", Obj(items[:4] + [("capacity", 480)] + items[4:]), "member capacity appears twice with the same value")
    R("dup-last-valid", Obj(items[:1] + [("operator", "northline")] + items[1:]),
      "operator twice: first invalid, last valid (last-wins parsers accept)")
    R("dup-first-valid", Obj(items[:2] + [("operator", "northline")] + items[2:]),
      "operator twice: first valid, last invalid (first-wins parsers accept)")
    R("dup-escaped-name", Obj(items[:4] + [(Raw('"capac\\u0069ty"'), 480)] + items[4:]),
      "capacity and capac\\u0069ty are the same name once escapes are decoded")
    r = copy.deepcopy(B)
    r["stops"][1] = Obj(list(r["stops"][1].items()) + [("platform", 2)])
    R("dup-in-stop", r, "member platform twice inside the second stop object")

    # 2.3 / 2.4 non-JSON numbers and integer syntax
    R("cap-nan", m(("capacity",), Raw("NaN")), "NaN is not JSON")
    R("res-infinity", m(("reserved",), Raw("Infinity")), "Infinity is not JSON")
    R("cap-fraction", m(("capacity",), Raw("480.0")), "480.0 has a fraction part, not an integer")
    R("cap-exponent", m(("capacity",), Raw("48e1")), "48e1 has an exponent part, not an integer")
    R("plat-fraction", m(("stops", 0, "platform"), Raw("4.0")), "platform 4.0 has a fraction part")
    R("res-fraction", m(("reserved",), Raw("312.0")), "reserved 312.0 has a fraction part")
    R("res-true", m(("reserved",), True), "true is not an integer (bool is an int subclass in Python)")
    R("plat-true", m(("stops", 2, "platform"), True), "platform true where 1 is expected")
    A("res-neg-zero", m(("reserved",), Raw("-0")), "-0 is integer syntax with value 0, inside 0..capacity")
    R("cap-5000-digits", m(("capacity",), Raw("1" + "0" * 4999)),
      "5000-digit integer, beyond Python's default int conversion limit")
    R("cap-1e999", m(("capacity",), Raw("1e999")), "exponent overflowing a double to infinity")
    R("cap-string", m(("capacity",), "480"), "capacity as a string")
    depth = (MAX_BYTES - len(kit.encode(B)) - 64) // 2
    R("deep-nesting", m(("notes",), Raw("[" * depth + "]" * depth)),
      "notes is an array nested %d deep (recursion depth)" % depth)

    # 3.1 members
    for k in REQUIRED:
        R("missing-" + k, kit.without(B, (k,)), "required member %s is absent" % k)
    R("extra-member", Obj(items + [("platform", 4)]), "unknown top-level member platform")

    # 3.2 service_id
    for pid, v, why in [
        ("sid-lower", "nr4417", "lowercase letters"),
        ("sid-long", "NR44170", "seven characters; an unanchored pattern matches"),
        ("sid-newline", "NR4417\n", "trailing newline; Python's $ matches before it"),
        ("sid-arabic-digits", "NR\u0664\u0664\u0661\u0667", "Arabic-Indic digits match \\d and isdigit but are not ASCII"),
        ("sid-nonascii-letter", "\u00c4R4417", "\u00c4 is uppercase but not ASCII A-Z"),
        ("sid-digit-for-letter", "N24417", "digit in the second letter position"),
        ("sid-number", 4417, "service_id as a number"),
    ]:
        R(pid, m(("service_id",), v), "service_id: " + why)

    # 3.3 operator
    for pid, v, why in [
        ("op-lower", "northline", "wrong case"),
        ("op-trailing-space", "METRO ", "trailing space"),
        ("op-substring", "METR", "prefix/substring of a valid operator"),
        ("op-list", ["METRO"], "a list holding a valid operator (unhashable)"),
    ]:
        R(pid, m(("operator",), v), "operator: " + why)

    # 3.4 service_date
    for pid, v, ok, why in [
        ("date-min", "2025-01-01", True, "first allowed date"),
        ("date-below", "2024-12-31", False, "day before the first allowed date"),
        ("date-max", "2030-12-31", True, "last allowed date"),
        ("date-above", "2031-01-01", False, "day after the last allowed date"),
        ("date-leap", "2028-02-29", True, "29 February in leap year 2028"),
        ("date-nonleap", "2027-02-29", False, "29 February in non-leap year 2027"),
        ("date-feb30", "2028-02-30", False, "30 February does not exist"),
        ("date-apr31", "2026-04-31", False, "31 April does not exist"),
        ("date-month13", "2026-13-01", False, "month 13"),
        ("date-day00", "2026-03-00", False, "day 00"),
        ("date-short-fields", "2026-3-14", False, "one-digit month (strptime accepts it)"),
        ("date-basic-format", "20260314", False, "ISO basic format (date.fromisoformat accepts it)"),
        ("date-arabic-digits", "\u0662\u0660\u0662\u0666-03-14", False, "Arabic-Indic digits in the year"),
        ("date-number", 20260314, False, "service_date as a number"),
    ]:
        (A if ok else R)(pid, m(("service_date",), v), "service_date: " + why)

    # 3.5 capacity / 3.6 reserved
    R("cap-49", m(("capacity",), 49, BNR), "capacity 49, just below the minimum (no reserved)")
    A("cap-50", m(("capacity",), 50, BNR), "capacity 50, the minimum (no reserved)")
    A("cap-1200", m(("capacity",), 1200), "capacity 1200, the maximum")
    R("cap-1201", m(("capacity",), 1201), "capacity 1201, just above the maximum")
    r = m(("capacity",), 0)
    r["reserved"] = 0
    R("cap-0", r, "capacity 0 with reserved 0 (a load-factor division would divide by zero)")
    for pid, v, ok, why in [
        ("res-neg1", -1, False, "reserved -1"),
        ("res-zero", 0, True, "reserved 0, the minimum"),
        ("res-eq-cap", 480, True, "reserved equal to capacity"),
        ("res-cap-plus1", 481, False, "reserved one above capacity (still below 1200)"),
        ("res-null", None, False, "reserved null is not an integer"),
    ]:
        (A if ok else R)(pid, m(("reserved",), v), why)

    # 3.7 stops: list and stop objects
    R("stops-one", m(("stops",), B["stops"][:1]), "stops with a single stop")
    R("stops-empty", m(("stops",), []), "stops is an empty array")
    R("stops-object", m(("stops",), B["stops"][0]), "stops is an object instead of an array")
    R("stop-null", m(("stops", 2), None), "third stop is null")
    r = copy.deepcopy(B)
    r["stops"][2]["name"] = "Darlington"
    R("stop-extra-member", r, "third stop has an extra member")
    R("stop-missing-platform", kit.without(B, ("stops", 2, "platform")), "third stop has no platform")
    R("stop-first-arr-absent", kit.without(B, ("stops", 0, "arr")), "first stop omits arr instead of null")
    for pid, v, why in [
        ("code-lower", "dar", "lowercase"),
        ("code-four", "DARL", "four letters; an unanchored pattern matches"),
        ("code-digit", "DA1", "digit (isupper() is still true)"),
        ("code-nonascii", "D\u00c4R", "non-ASCII capital letter"),
        ("code-number", 123, "a number"),
        ("code-list", ["DAR"], "a list (unhashable)"),
        ("code-dup-first", "LDS", "same as the first stop's code"),
    ]:
        R(pid, m(("stops", 2, "code"), v), "third stop code: " + why)

    # 3.7 times
    for pid, k, key, v, ok, why in [
        ("time-2400", 4, "arr", "24:00", False, "last arr 24:00 (hour above 23)"),
        ("time-2359", 4, "arr", "23:59", True, "last arr 23:59, the latest time"),
        ("time-0000", 0, "dep", "00:00", True, "first dep 00:00, the earliest time"),
        ("time-min60", 0, "dep", "06:60", False, "minute 60"),
        ("time-one-digit-hour", 0, "dep", "7:05", False, "one-digit hour (strptime accepts it)"),
        ("time-seconds", 0, "dep", "07:05:00", False, "seconds appended; an unanchored pattern matches"),
        ("time-number", 0, "dep", 705, False, "a number"),
        ("time-arabic-digits", 0, "dep", "\u0660\u0667:\u0660\u0665", False, "Arabic-Indic digits"),
        ("time-newline", 0, "dep", "07:05\n", False, "trailing newline"),
    ]:
        (A if ok else R)(pid, stops_with((k, key, v)), "time: " + why)

    # 3.7 roles
    for pid, k, key, v, why in [
        ("role-first-arr-time", 0, "arr", "07:00", "first stop has an arrival time"),
        ("role-first-dep-null", 0, "dep", None, "first stop has dep null"),
        ("role-last-dep-time", 4, "dep", "10:20", "last stop has a departure time"),
        ("role-last-arr-null", 4, "arr", None, "last stop has arr null"),
        ("role-mid-arr-null", 2, "arr", None, "middle stop has arr null"),
        ("role-mid-dep-null", 2, "dep", None, "middle stop has dep null"),
    ]:
        R(pid, stops_with((k, key, v)), why)

    # 3.7 dwell and order
    for pid, edits, ok, why in [
        ("dwell-15", [(1, "dep", "07:46")], True, "dwell 15 minutes, the maximum"),
        ("dwell-16", [(1, "dep", "07:47")], False, "dwell 16 minutes"),
        ("dwell-0", [(1, "dep", "07:31")], True, "dwell 0 (arr equal to dep)"),
        ("dwell-negative", [(1, "arr", "07:34"), (1, "dep", "07:31")], False, "dep earlier than arr"),
        ("dwell-15-over-hour", [(3, "arr", "08:50"), (3, "dep", "09:05")], True, "dwell 15 across an hour boundary"),
        ("dwell-16-over-hour", [(3, "arr", "08:50"), (3, "dep", "09:06")], False, "dwell 16 across an hour boundary"),
        ("order-equal", [(2, "arr", "07:34"), (2, "dep", "07:36")], False, "arr equal to the previous dep"),
        ("order-plus1", [(2, "arr", "07:35"), (2, "dep", "07:37")], True, "arr one minute after the previous dep"),
        ("order-before-prev-dep", [(2, "arr", "07:32"), (2, "dep", "07:36")], False,
         "arr after the previous arr but before the previous dep"),
        ("order-last-equal", [(4, "arr", "08:40")], False, "last arr equal to the previous dep"),
        ("order-wraps-midnight", [(3, "arr", "23:36"), (3, "dep", "23:40"), (4, "arr", "00:12")], False,
         "last arrival after midnight (service would cross midnight)"),
    ]:
        (A if ok else R)(pid, stops_with(*edits), why)

    # 3.7 platform
    R("plat-0", stops_with((2, "platform", 0)), "platform 0, just below the minimum")
    A("plat-12", stops_with((3, "platform", 12)), "platform 12, the maximum")
    R("plat-13", stops_with((3, "platform", 13)), "platform 13, just above the maximum")
    R("plat-string", stops_with((0, "platform", "4")), "platform as a string")

    # 3.8 cancelled
    for pid, v, ok, why in [
        ("canc-one", ["YRK"], True, "one intermediate stop"),
        ("canc-empty", [], False, "empty array"),
        ("canc-first", ["LDS"], False, "the first stop"),
        ("canc-last", ["EDB"], False, "the last stop"),
        ("canc-unknown", ["KGX"], False, "a code not in stops"),
        ("canc-dup", ["YRK", "YRK"], False, "the same code twice"),
        ("canc-string", "YRK", False, "a string, not an array"),
        ("canc-number-elem", [1], False, "a number element"),
        ("canc-list-elem", [["YRK"]], False, "a list element (unhashable)"),
    ]:
        (A if ok else R)(pid, m(("cancelled",), v), "cancelled: " + why)

    # 3.9 notes
    for pid, v, ok, why in [
        ("notes-200", NOTES_ASCII, True, "200 ASCII characters (with escaped quote and backslash)"),
        ("notes-201", NOTES_ASCII + "x", False, "201 characters"),
        ("notes-200-latin", "\u00e9" * 200, True, "200 two-byte characters (400 bytes)"),
        ("notes-200-astral", "\U0001F686" * 200, True, "200 astral characters (400 UTF-16 units)"),
        ("notes-200-escaped", Raw('"' + "\\u00e9\\u0041" * 100 + '"'), True,
         "200 characters written as \\u escapes (1200 source characters)"),
        ("notes-null", None, False, "null"),
        ("notes-number", 5, False, "a number"),
    ]:
        (A if ok else R)(pid, m(("notes",), v), "notes: " + why)


def _layer2(kit, ps):
    """List lengths, and list-element violations at chosen positions."""
    def add(pid, p, ok, why, prio=2):
        ps.add("L2-" + pid, render_params(kit, p), why, 2, "A" if ok else "R", prio)

    def P(**kw):
        p = dict(NORMAL)
        p.update(kw)
        return p

    def post(fn):
        return [fn]

    for n in (2, 13, 23, 24):
        add("stops-len-%d" % n, P(n=n), True, "%d stops" % n)
    add("stops-len-25", P(n=25), False, "25 stops, one above the maximum")

    def set_stop(k, key, v):
        return lambda r: r["stops"][k].__setitem__(key, v)

    def copy_code(src, dst):
        return lambda r: r["stops"][dst].__setitem__("code", r["stops"][src]["code"])

    for a, b in ((0, 23), (11, 12), (0, 1), (22, 23), (5, 17)):
        add("dup-code-%d-%d" % (a, b), P(n=24, post=post(copy_code(a, b))), False,
            "24 stops; stop %d repeats the code of stop %d" % (b, a))
    for k in (0, 15, 23):
        add("code-lower-at-%d" % k, P(n=24, post=post(lambda r, k=k: r["stops"][k].__setitem__(
            "code", r["stops"][k]["code"].lower()))), False, "24 stops; lowercase code at stop %d" % k)
    for k in (0, 10, 23):
        add("plat13-at-%d" % k, P(n=24, post=post(set_stop(k, "platform", 13))), False,
            "24 stops; platform 13 at stop %d" % k)
    for k in (1, 11, 22):
        add("dwell16-at-%d" % k, P(n=24, dwells={k: 16}), False, "24 stops; dwell 16 at stop %d" % k)
    for k in (1, 17, 23):
        add("order-eq-at-%d" % k, P(n=24, gaps={k: 0}), False,
            "24 stops; arr of stop %d equals the previous dep" % k)
    for k in (0, 12, 23):
        add("extra-member-at-%d" % k, P(n=24, post=post(set_stop(k, "name", "x"))), False,
            "24 stops; extra member in stop %d" % k)
    add("mid-arr-null-at-1", P(n=24, post=post(set_stop(1, "arr", None))), False, "24 stops; stop 1 arr null")
    add("mid-dep-null-at-22", P(n=24, post=post(set_stop(22, "dep", None))), False, "24 stops; stop 22 dep null")
    add("time-1digit-at-2", P(n=24, post=post(lambda r: r["stops"][2].__setitem__(
        "arr", r["stops"][2]["arr"].lstrip("0")))), False, "24 stops; one-digit hour in the arr of stop 2")
    add("time-2400-at-23", P(n=24, post=post(set_stop(23, "arr", "24:00"))), False, "24 stops; last arr 24:00")

    # minimum lengths
    add("min2-dup-code", P(n=2, post=post(copy_code(0, 1))), False, "2 stops with the same code")
    add("min2-order-equal", P(n=2, gaps={1: 0}), False, "2 stops; last arr equals first dep")
    add("min3-dwell16", P(n=3, dwells={1: 16}), False, "3 stops; the only middle stop dwells 16")
    add("min3-canc", P(n=3, canc="one"), True, "3 stops; cancelled names the only middle stop")

    # cancelled list positions and sizes
    mids = CODES_PLAIN[1:23]
    add("canc-all-22", P(n=24, canc="all"), True, "24 stops, all 22 intermediate stops cancelled")
    add("canc-every-other", P(n=24, canc=mids[::2]), True, "24 stops, 11 alternate intermediate stops cancelled")
    for pos, label in ((0, "first"), (11, "middle"), (21, "last")):
        lst = list(mids)
        lst[pos] = CODES_PLAIN[0]
        add("canc-origin-at-%s" % label, P(n=24, canc=lst), False,
            "22-element cancelled with the first stop's code in the %s position" % label)
    add("canc-dest-at-end", P(n=24, canc=mids[:21] + [CODES_PLAIN[23]]), False,
        "cancelled ends with the last stop's code")
    add("canc-dup-at-end", P(n=24, canc=mids + [mids[0]]), False, "23-element cancelled whose last element repeats the first")
    add("canc-unknown-middle", P(n=24, canc=mids[:10] + ["GLC"] + mids[11:]), False,
        "22-element cancelled with an unknown code in the middle")

    # byte positions and sizes
    pn = P(notes="Quiet coach A.")
    early = make_record(pn)
    early = {"notes": early.pop("notes"), **early}
    ps.add("L2-utf8-bad-early", kit.inject(early, ("notes",), b"\xff"),
           "invalid byte FF in the first member, near the start of the input", 2, "R")
    late = kit.inject(make_record(pn), ("notes",), b"\xff")
    ps.add("L2-utf8-bad-late", kit.pad(late, MAX_BYTES - 8, "inner"),
           "invalid byte FF in notes after about 32000 bytes of whitespace", 2, "R")
    wide = kit.encode(make_record(P(notes="\U0001F686" * 200)))
    ps.add("L2-size-max-multibyte", kit.pad(wide, MAX_BYTES, "start"),
           "exactly 32768 bytes with 200 four-byte characters (fewer than 32768 characters)", 2, "A")
    ps.add("L2-size-over-multibyte", kit.pad(wide, MAX_BYTES + 1, "end"),
           "32769 bytes but only 32169 characters", 2, "R")

    # duplicate names at the ends of the member lists
    r = make_record(P())
    ps.add("L2-dup-first-last", kit.Obj(list(r.items()) + [("service_id", r["service_id"])]),
           "service_id is both the first and the last member", 2, "R")
    r = make_record(P(n=24))
    r["stops"][23] = kit.Obj(list(r["stops"][23].items()) + [("code", r["stops"][23]["code"])])
    ps.add("L2-dup-in-last-stop", r, "24 stops; the last stop has member code twice", 2, "R")


# layer 3 factors: valid boundary values of each rule
FACTORS = [
    ("sid", ["AA0000", "ZZ9999"]),
    ("op", ["NORTHLINE", "COASTAL", "METRO"]),
    ("date", ["2025-01-01", "2030-12-31", "2028-02-29"]),
    ("cap", [50, 1200]),
    ("res", ["absent", "zero", "full"]),
    ("n", [2, 3, 24]),
    ("timing", ["edge", "tight", "zero"]),
    ("plat", ["one", "twelve"]),
    ("canc", ["absent", "one", "all"]),
    ("notes", ["absent", "empty", "max_ascii", "max_wide"]),
    ("style", ["pretty", "compact", "crlf_rev", "uescape"]),
    ("codes", ["plain", "edge"]),
    ("pad", ["none", "max"]),
]


def _allowed(p):
    return not (p.get("n") == 2 and p.get("canc", "absent") != "absent")


def _describe(p):
    def short(v):
        if isinstance(v, list):
            return "list[%d]" % len(v)
        if isinstance(v, str) and len(v) > 12:
            return "str[%d]" % len(v)
        return str(v)
    return " ".join("%s=%s" % (name, short(p[name])) for name, _ in FACTORS)


def _v_sid(p, r):
    p["sid"] = p["sid"].lower()
    return "service_id lowercase"


def _v_op(p, r):
    p["op"] = p["op"].lower()
    return "operator lowercase"


def _v_date(p, r):
    p["date"] = {"2025-01-01": "2024-12-31", "2030-12-31": "2031-01-01",
                 "2028-02-29": "2029-02-29"}[p["date"]]
    return "service_date %s" % p["date"]


def _v_cap(p, r):
    p["cap"] = {50: 49, 1200: 1201}[p["cap"]]
    return "capacity %d" % p["cap"]


def _v_res(p, r):
    p["res"] = p["cap"] + 1
    return "reserved = capacity + 1"


def _v_dup_code(p, r):
    p["post"] = [lambda rec: rec["stops"][-1].__setitem__("code", rec["stops"][0]["code"])]
    return "last stop repeats the first code"


def _v_dwell(p, r):
    p["n"] = max(p["n"], 3)
    p["dwells"] = {p["n"] // 2: 16}
    return "dwell 16 at stop %d" % (p["n"] // 2)


def _v_order(p, r):
    k = p["n"] - 1 if r % 2 else max(1, p["n"] // 2)
    p["gaps"] = {k: 0}
    return "arr of stop %d equals previous dep" % k


def _v_plat(p, r):
    v = 0 if p["plat"] == "one" else 13
    p["post"] = [lambda rec: rec["stops"][-1].__setitem__("platform", v)]
    return "last stop platform %d" % v


def _v_canc(p, r):
    first = codes_for(p["codes"], p["n"])[0]
    base = [] if p["canc"] == "absent" else make_record(dict(p, post=[])).get("cancelled", [])
    p["canc"] = base + [first]
    return "cancelled includes the first stop"


def _v_notes(p, r):
    if p["notes"] == "max_wide":
        p["notes"] = NOTES_WIDE + "\u00e9"
        return "notes 201 multi-byte characters"
    if r == 2:
        p["notes"] = " " + NOTES_ASCII[:199] + " "
        return "notes 201 characters with a space at each end (199 after strip)"
    p["notes"] = NOTES_ASCII + "x"
    return "notes 201 characters"


def _v_extra(p, r):
    p["post"] = [lambda rec: rec.__setitem__("via", "x")]
    return "extra member via"


def _v_intsyntax(p, r):
    if r == 0:
        p["cap_raw"] = ("RAW", "%d.0" % p["cap"])
        return "capacity %d.0" % p["cap"]
    if r == 1:
        v = "%d.0" % (1 if p["plat"] == "one" else 12)
        p["post"] = [lambda rec: rec["stops"][0].__setitem__("platform", ("RAW", v))]
        return "first platform %s" % v
    p["cap_raw"] = ("RAW", {50: "5e1", 1200: "12e2"}[p["cap"]])
    return "capacity %s" % p["cap_raw"][1]


def _v_size(p, r):
    p["pad"] = "over"
    return "padded to 32769 bytes"


VIOLATIONS = [  # (name, function, rows)
    ("sid", _v_sid, 3), ("op", _v_op, 3), ("date", _v_date, 3), ("cap", _v_cap, 3),
    ("res", _v_res, 3), ("dupcode", _v_dup_code, 3), ("dwell", _v_dwell, 3),
    ("order", _v_order, 3), ("plat", _v_plat, 3), ("canc", _v_canc, 3),
    ("notes", _v_notes, 3), ("extra", _v_extra, 3), ("intsyn", _v_intsyntax, 3),
    ("size", _v_size, 2)]


def _layer3(kit, ps):
    """Pairs: a covering array of valid boundary values (every pair of
    boundary values of two rules appears together), then each rule's
    violation next to every boundary value of the other rules."""
    rows = kit.pairwise(FACTORS, _allowed)
    for i, row in enumerate(rows):
        ps.add("L3-ok-%02d" % i, render_params(kit, row), "valid; boundary values together: " + _describe(row), 3, "A")
    for t, (vname, vfn, count) in enumerate(VIOLATIONS):
        for r, row in enumerate(kit.spread(FACTORS, count, offset=t)):
            p = dict(row)
            if not _allowed(p):
                p["canc"] = "absent"
            what = vfn(p, r)
            ps.add("L3-%s-%d" % (vname, r), render_params(kit, p),
                   "%s; record: %s" % (what, _describe(p)), 3, "R")
