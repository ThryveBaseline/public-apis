"""Examiner's own reading of CONTRACT.md (GEN-03 v1). Written from the contract text only.

ref(raw) -> (bool, reason). Section numbers in reasons.
"""
import datetime
import json
import re


class _Dup(Exception):
    pass


class _Flt(str):
    """marker: a JSON number written with fraction or exponent part (2.4)"""


def _hook(pairs):
    seen = set()
    for k, _ in pairs:
        if k in seen:
            raise _Dup(k)
        seen.add(k)
    return dict(pairs)


def _const(name):
    raise ValueError("2.3 " + name)


_ID = re.compile(r"[A-Z]{2}[0-9]{4}", re.ASCII)
_CODE = re.compile(r"[A-Z]{3}", re.ASCII)
_DATE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})", re.ASCII)
_TIME = re.compile(r"([0-9]{2}):([0-9]{2})", re.ASCII)
REQ = {"service_id", "operator", "service_date", "capacity", "stops"}
OPT = {"reserved", "cancelled", "notes"}


def is_int(v):
    return type(v) is int


def time_min(v):
    if not isinstance(v, str):
        return None
    m = _TIME.fullmatch(v)
    if not m:
        return None
    h, mi = int(m.group(1)), int(m.group(2))
    if h > 23 or mi > 59:
        return None
    return h * 60 + mi


def ref(raw):
    if len(raw) > 32768:
        return False, "1.1 too long"
    if raw[:3] == b"\xef\xbb\xbf":
        return False, "1.2 BOM"
    try:
        text = raw.decode("utf-8", "strict")
    except UnicodeDecodeError:
        return False, "1.3 utf8"
    try:
        obj = json.loads(text, object_pairs_hook=_hook, parse_constant=_const,
                         parse_float=_Flt)
    except _Dup as e:
        return False, "2.2 dup " + repr(e)
    except RecursionError:
        return False, "2.1 too deep"
    except ValueError as e:
        return False, "2.1/2.3 json " + str(e)[:60]
    if not isinstance(obj, dict):
        return False, "2.1 not object"
    keys = set(obj)
    if not REQ <= keys:
        return False, "3.1 missing " + str(sorted(REQ - keys))
    if keys - REQ - OPT:
        return False, "3.1 extra " + str(sorted(keys - REQ - OPT))
    sid = obj["service_id"]
    if not (isinstance(sid, str) and _ID.fullmatch(sid)):
        return False, "3.2 service_id"
    if not (isinstance(obj["operator"], str) and obj["operator"] in ("NORTHLINE", "COASTAL", "METRO")):
        return False, "3.3 operator"
    sd = obj["service_date"]
    if not isinstance(sd, str):
        return False, "3.4 date type"
    m = _DATE.fullmatch(sd)
    if not m:
        return False, "3.4 date format"
    try:
        d = datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return False, "3.4 not a real date"
    if not (datetime.date(2025, 1, 1) <= d <= datetime.date(2030, 12, 31)):
        return False, "3.4 date range"
    cap = obj["capacity"]
    if not (is_int(cap) and 50 <= cap <= 1200):
        return False, "3.5 capacity"
    if "reserved" in obj:
        r = obj["reserved"]
        if not (is_int(r) and 0 <= r <= cap):
            return False, "3.6 reserved"
    stops = obj["stops"]
    if not (isinstance(stops, list) and 2 <= len(stops) <= 24):
        return False, "3.7 stops array/len"
    codes = []
    prev_dep = None
    n = len(stops)
    for i, s in enumerate(stops):
        if not isinstance(s, dict):
            return False, "3.7 stop %d not object" % i
        if set(s) != {"code", "arr", "dep", "platform"}:
            return False, "3.7 stop %d members" % i
        c = s["code"]
        if not (isinstance(c, str) and _CODE.fullmatch(c)):
            return False, "3.7 stop %d code" % i
        if c in codes:
            return False, "3.7 stop %d dup code" % i
        codes.append(c)
        for f in ("arr", "dep"):
            if s[f] is not None and time_min(s[f]) is None:
                return False, "3.7 stop %d %s time format" % (i, f)
        p = s["platform"]
        if not (is_int(p) and 1 <= p <= 12):
            return False, "3.7 stop %d platform" % i
        a = None if s["arr"] is None else time_min(s["arr"])
        dp = None if s["dep"] is None else time_min(s["dep"])
        if i == 0:
            if not (a is None and dp is not None):
                return False, "3.7 first stop roles"
        elif i == n - 1:
            if not (a is not None and dp is None):
                return False, "3.7 last stop roles"
        else:
            if a is None or dp is None:
                return False, "3.7 stop %d middle roles" % i
            if not (a <= dp and dp - a <= 15):
                return False, "3.7 stop %d dwell" % i
        if i > 0:
            if not (a > prev_dep):
                return False, "3.7 stop %d order" % i
        prev_dep = dp
    if "cancelled" in obj:
        cl = obj["cancelled"]
        if not (isinstance(cl, list) and len(cl) >= 1):
            return False, "3.8 cancelled array"
        mids = set(codes[1:-1])
        seen = []
        for x in cl:
            if not isinstance(x, str):
                return False, "3.8 non-string"
            if x in seen:
                return False, "3.8 dup"
            seen.append(x)
            if x not in mids:
                return False, "3.8 not middle stop"
    if "notes" in obj:
        nt = obj["notes"]
        if not (isinstance(nt, str) and len(nt) <= 200):
            return False, "3.9 notes"
    return True, "ok"
