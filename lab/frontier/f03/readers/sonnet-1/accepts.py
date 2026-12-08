import json, re, datetime
from decimal import Decimal, InvalidOperation

def _bad(_):
    raise ValueError("bad constant")

def _pairs(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError("dup")
        d[k] = v
    return d

def _nosur(s):
    return not any(0xD800 <= ord(c) <= 0xDFFF for c in s)

def _walk(v):
    if isinstance(v, str):
        return _nosur(v)
    if isinstance(v, dict):
        return all(_nosur(k) and _walk(x) for k, x in v.items())
    if isinstance(v, list):
        return all(_walk(x) for x in v)
    return True

_ST = re.compile(r'[A-Z]{2}[0-9]{1,4}')
_SE = re.compile(r'S[0-9]{2}')
_T = re.compile(r'([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})Z')
_RANGE = {"C": (-50, 60), "F": (-58, 140), "K": (223, 333)}

def _isnum(x):
    return isinstance(x, (int, Decimal)) and not isinstance(x, bool)

def _check(raw):
    if not isinstance(raw, (bytes, bytearray)) or len(raw) > 16384:
        return False
    if raw.startswith(b'\xef\xbb\xbf'):
        return False
    text = bytes(raw).decode('utf-8')
    v = json.loads(text, parse_float=Decimal, parse_constant=_bad,
                   object_pairs_hook=_pairs)
    if not _walk(v):
        return False
    if not isinstance(v, dict):
        return False
    allowed = {"station", "unit", "calibrated", "label", "note", "readings"}
    req = {"station", "unit", "calibrated", "label", "readings"}
    if not req <= set(v) or not set(v) <= allowed:
        return False
    st = v["station"]
    if not (isinstance(st, str) and _ST.fullmatch(st)):
        return False
    unit = v["unit"]
    if not (isinstance(unit, str) and unit in _RANGE):
        return False
    cal = v["calibrated"]
    if not isinstance(cal, bool):
        return False
    lab = v["label"]
    if not (isinstance(lab, str) and 1 <= len(lab) <= 16):
        return False
    if "note" in v and not isinstance(v["note"], str):
        return False
    rs = v["readings"]
    if not (isinstance(rs, list) and 1 <= len(rs) <= 50):
        return False
    lo, hi = _RANGE[unit]
    times = []
    seen = {}
    for r in rs:
        if not isinstance(r, dict):
            return False
        if not {"t", "sensor", "value"} <= set(r) or not set(r) <= {"t", "sensor", "value", "q"}:
            return False
        t = r["t"]
        if not isinstance(t, str):
            return False
        m = _T.fullmatch(t)
        if not m:
            return False
        Y, Mo, D, H, Mi, S = map(int, m.groups())
        if not (2000 <= Y <= 2099 and H <= 23 and Mi <= 59 and S <= 59):
            return False
        dt = datetime.datetime(Y, Mo, D, H, Mi, S)  # ValueError if invalid
        s = r["sensor"]
        if not (isinstance(s, str) and _SE.fullmatch(s)):
            return False
        val = r["value"]
        if not _isnum(val):
            return False
        d = Decimal(val)
        if not d.is_finite():
            return False
        if d != d.quantize(Decimal('0.01')):
            return False
        if not (lo <= d <= hi):
            return False
        if "q" in r:
            q = r["q"]
            if not (isinstance(q, int) and not isinstance(q, bool) and 0 <= q <= 3):
                return False
        if not cal:
            if "q" not in r or r["q"] != 0:
                return False
        if times and dt < times[-1]:
            return False
        times.append(dt)
        key = dt.replace(second=0)
        ss = seen.setdefault(key, set())
        if s in ss:
            return False
        ss.add(s)
    if (times[-1] - times[0]).total_seconds() > 86400:
        return False
    return True

def accepts(raw: bytes) -> bool:
    try:
        return _check(raw) is True
    except BaseException:
        return False
