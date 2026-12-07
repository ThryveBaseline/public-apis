"""Second, independent reading of CONTRACT.md, used only to cross-check
oracle.py (selftest.py). Built on different machinery on purpose: the
standard json module with hooks, anchored ASCII regexes and datetime.date,
instead of strictjson.py and hand-written character and calendar checks."""
import datetime
import json
import re


class _Reject(Exception):
    pass


class _NonInteger:
    def __init__(self, text):
        self.text = text


def _pairs(pairs):
    names = [k for k, _ in pairs]
    if len(set(names)) != len(names):
        raise _Reject("duplicate name")
    return dict(pairs)


def _constant(name):
    raise _Reject(name)


_SID = re.compile(r"[A-Z]{2}[0-9]{4}", re.ASCII)
_DATE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})", re.ASCII)
_TIME = re.compile(r"([01][0-9]|2[0-3]):([0-5][0-9])", re.ASCII)
_CODE = re.compile(r"[A-Z]{3}", re.ASCII)


def _is_int(v):
    return type(v) is int


def alt_verify(raw):
    if len(raw) > 32768 or raw[:3] == b"\xef\xbb\xbf":
        return False
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return False
    try:
        doc = json.loads(text, object_pairs_hook=_pairs, parse_constant=_constant,
                         parse_float=_NonInteger)
    except (ValueError, RecursionError, _Reject):
        return False
    return _check(doc)


def _check(d):
    if type(d) is not dict:
        return False
    req = {"service_id", "operator", "service_date", "capacity", "stops"}
    keys = set(d)
    if not req <= keys or not keys <= req | {"reserved", "cancelled", "notes"}:
        return False
    if type(d["service_id"]) is not str or not _SID.fullmatch(d["service_id"]):
        return False
    if type(d["operator"]) is not str or d["operator"] not in ("NORTHLINE", "COASTAL", "METRO"):
        return False
    sd = d["service_date"]
    m = _DATE.fullmatch(sd) if type(sd) is str else None
    if not m:
        return False
    try:
        day = datetime.date(int(m[1]), int(m[2]), int(m[3]))
    except ValueError:
        return False
    if not datetime.date(2025, 1, 1) <= day <= datetime.date(2030, 12, 31):
        return False
    cap = d["capacity"]
    if not _is_int(cap) or not 50 <= cap <= 1200:
        return False
    if "reserved" in d and (not _is_int(d["reserved"]) or not 0 <= d["reserved"] <= cap):
        return False
    stops = d["stops"]
    if type(stops) is not list or not 2 <= len(stops) <= 24:
        return False
    times = []
    for s in stops:
        if type(s) is not dict or set(s) != {"code", "arr", "dep", "platform"}:
            return False
        if type(s["code"]) is not str or not _CODE.fullmatch(s["code"]):
            return False
        if not _is_int(s["platform"]) or not 1 <= s["platform"] <= 12:
            return False
        pair = []
        for k in ("arr", "dep"):
            v = s[k]
            if v is None:
                pair.append(None)
            elif type(v) is str and _TIME.fullmatch(v):
                pair.append(int(v[:2]) * 60 + int(v[3:]))
            else:
                return False
        times.append(pair)
    codes = [s["code"] for s in stops]
    if len(set(codes)) != len(codes):
        return False
    if times[0][0] is not None or times[0][1] is None:
        return False
    if times[-1][0] is None or times[-1][1] is not None:
        return False
    for a, b in times[1:-1]:
        if a is None or b is None or not 0 <= b - a <= 15:
            return False
    for k in range(1, len(times)):
        if not times[k][0] > times[k - 1][1]:
            return False
    if "cancelled" in d:
        c = d["cancelled"]
        if type(c) is not list or not c or any(type(x) is not str for x in c):
            return False
        if len(set(c)) != len(c) or not set(c) <= set(codes[1:-1]):
            return False
    if "notes" in d and (type(d["notes"]) is not str or len(d["notes"]) > 200):
        return False
    return True
