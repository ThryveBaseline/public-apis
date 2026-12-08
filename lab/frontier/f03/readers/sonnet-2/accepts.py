import json, re
from decimal import Decimal
from datetime import datetime

_ST = re.compile(r'[A-Z]{2}[0-9]{1,4}')
_SE = re.compile(r'S[0-9]{2}')
_T = re.compile(r'([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})Z')
_RANGE = {"C": (-50, 60), "F": (-58, 140), "K": (223, 333)}


def _pairs(p):
    d = {}
    for k, v in p:
        if k in d:
            raise ValueError("dup")
        d[k] = v
    return d


def _bad_const(s):
    raise ValueError("const")


def _has_surr(x):
    if isinstance(x, str):
        return any(0xD800 <= ord(c) <= 0xDFFF for c in x)
    if isinstance(x, dict):
        return any(_has_surr(k) or _has_surr(v) for k, v in x.items())
    if isinstance(x, list):
        return any(_has_surr(v) for v in x)
    return False


def _places_ok(v):
    if isinstance(v, int):
        return True
    sign, digits, exp = v.as_tuple()
    if not isinstance(exp, int):
        return False
    digits = list(digits)
    while digits and digits[-1] == 0:
        digits.pop()
        exp += 1
    if not digits:
        return True
    return exp >= -2


def _check(raw):
    if len(raw) > 16384 or raw.startswith(b"\xef\xbb\xbf"):
        return False
    text = raw.decode("utf-8")
    doc = json.loads(text, object_pairs_hook=_pairs, parse_constant=_bad_const,
                     parse_float=Decimal)
    if _has_surr(doc):
        return False
    if not isinstance(doc, dict):
        return False
    req = {"station", "unit", "calibrated", "label", "readings"}
    if not req <= set(doc) or not set(doc) <= req | {"note"}:
        return False
    s = doc["station"]
    if not isinstance(s, str) or not _ST.fullmatch(s):
        return False
    unit = doc["unit"]
    if not isinstance(unit, str) or unit not in _RANGE:
        return False
    cal = doc["calibrated"]
    if not isinstance(cal, bool):
        return False
    lab = doc["label"]
    if not isinstance(lab, str) or not (1 <= len(lab) <= 16):
        return False
    if "note" in doc and not isinstance(doc["note"], str):
        return False
    rs = doc["readings"]
    if not isinstance(rs, list) or not (1 <= len(rs) <= 50):
        return False
    lo, hi = _RANGE[unit]
    times = []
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
        y, mo, d, h, mi, se = map(int, m.groups())
        if not (2000 <= y <= 2099) or h > 23 or mi > 59 or se > 59:
            return False
        try:
            dt = datetime(y, mo, d, h, mi, se)
        except ValueError:
            return False
        sn = r["sensor"]
        if not isinstance(sn, str) or not _SE.fullmatch(sn):
            return False
        v = r["value"]
        if isinstance(v, bool) or not isinstance(v, (int, Decimal)):
            return False
        if not _places_ok(v) or not (lo <= v <= hi):
            return False
        if "q" in r:
            q = r["q"]
            if isinstance(q, bool) or not isinstance(q, int) or not (0 <= q <= 3):
                return False
        elif not cal:
            return False
        if not cal and r["q"] != 0:
            return False
        times.append((dt, sn))
    for i in range(1, len(times)):
        if times[i][0] < times[i - 1][0]:
            return False
    if (times[-1][0] - times[0][0]).total_seconds() > 86400:
        return False
    seen = set()
    for dt, sn in times:
        k = (dt.replace(second=0), sn)
        if k in seen:
            return False
        seen.add(k)
    return True


def accepts(raw):
    try:
        return _check(raw) is True
    except BaseException:
        return False
