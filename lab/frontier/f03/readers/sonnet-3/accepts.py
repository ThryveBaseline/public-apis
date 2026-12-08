import json, re, datetime
from decimal import Decimal

def _bad(x):
    raise ValueError

def _hook(pairs):
    d = {}
    for k, v in pairs:
        if k in d or _sur(k):
            raise ValueError
        d[k] = v
    return d

def _sur(s):
    return any(0xD800 <= ord(c) <= 0xDFFF for c in s)

RANGES = {"C": (-50, 60), "F": (-58, 140), "K": (223, 333)}
ST = re.compile(r'[A-Z]{2}[0-9]{1,4}')
SE = re.compile(r'S[0-9]{2}')
TT = re.compile(r'([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})Z')

def _parse_t(t):
    m = TT.fullmatch(t)
    if not m:
        return None
    y, mo, d, h, mi, s = map(int, m.groups())
    if not 2000 <= y <= 2099 or h > 23 or mi > 59 or s > 59:
        return None
    try:
        dt = datetime.datetime(y, mo, d, h, mi, s)
    except ValueError:
        return None
    return dt

def _check(raw):
    if not isinstance(raw, (bytes, bytearray)) or len(raw) > 16384:
        return False
    if raw.startswith(b"\xef\xbb\xbf"):
        return False
    text = bytes(raw).decode("utf-8")
    doc = json.loads(text, object_pairs_hook=_hook, parse_constant=_bad,
                     parse_float=Decimal)
    # check all strings for surrogates
    stack = [doc]
    while stack:
        x = stack.pop()
        if isinstance(x, str):
            if _sur(x):
                return False
        elif isinstance(x, list):
            stack.extend(x)
        elif isinstance(x, dict):
            stack.extend(x.values())
    if not isinstance(doc, dict):
        return False
    allowed = {"station", "unit", "calibrated", "label", "note", "readings"}
    req = allowed - {"note"}
    if not req <= set(doc) or not set(doc) <= allowed:
        return False
    if not isinstance(doc["station"], str) or not ST.fullmatch(doc["station"]):
        return False
    unit = doc["unit"]
    if not isinstance(unit, str) or unit not in RANGES:
        return False
    cal = doc["calibrated"]
    if not isinstance(cal, bool):
        return False
    lab = doc["label"]
    if not isinstance(lab, str) or not 1 <= len(lab) <= 16:
        return False
    if "note" in doc and not isinstance(doc["note"], str):
        return False
    rs = doc["readings"]
    if not isinstance(rs, list) or not 1 <= len(rs) <= 50:
        return False
    lo, hi = RANGES[unit]
    prev = first = None
    seen = {}
    for r in rs:
        if not isinstance(r, dict):
            return False
        if not {"t", "sensor", "value"} <= set(r) or not set(r) <= {"t", "sensor", "value", "q"}:
            return False
        if not isinstance(r["t"], str):
            return False
        dt = _parse_t(r["t"])
        if dt is None:
            return False
        if not isinstance(r["sensor"], str) or not SE.fullmatch(r["sensor"]):
            return False
        v = r["value"]
        if isinstance(v, bool):
            return False
        if isinstance(v, int):
            v = Decimal(v)
        elif not isinstance(v, Decimal):
            return False
        if not v.is_finite():
            return False
        if v != v.quantize(Decimal("0.01")) if abs(v) < Decimal("1e20") else True:
            return False
        if not lo <= v <= hi:
            return False
        if "q" in r:
            q = r["q"]
            if isinstance(q, bool) or not isinstance(q, int) or not 0 <= q <= 3:
                return False
        if not cal:
            if "q" not in r or r["q"] != 0:
                return False
        if prev is not None and dt < prev:
            return False
        prev = dt
        if first is None:
            first = dt
        if (dt - first).total_seconds() > 86400:
            return False
        key = r["t"][:16]
        s = seen.setdefault(key, set())
        if r["sensor"] in s:
            return False
        s.add(r["sensor"])
    return True

def accepts(raw):
    try:
        return bool(_check(raw))
    except BaseException:
        return False
