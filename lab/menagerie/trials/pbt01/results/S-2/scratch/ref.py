"""Independent reference verifier for CONTRACT.md (GEN-03). Pure stdlib.

ref_verdict(raw: bytes) -> (bool accepted, str reason)
"""
import datetime
import json
import re


class _Num:
    """A JSON number written with a fraction or exponent part."""
    def __init__(self, s):
        self.s = s


class _Reject(Exception):
    pass


def _pairs(pairs):
    seen = set()
    for k, _ in pairs:
        if k in seen:
            raise _Reject("duplicate member name %r" % k)
        seen.add(k)
    return dict(pairs)


def _const(name):
    raise _Reject("non-JSON constant %s" % name)


def _is_int(v):
    return type(v) is int


SID = re.compile(r"[A-Z]{2}[0-9]{4}")
CODE = re.compile(r"[A-Z]{3}")
TIME = re.compile(r"([0-9]{2}):([0-9]{2})")
DATE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")


def _time(v):
    if not isinstance(v, str):
        return None
    m = TIME.fullmatch(v)
    if not m:
        return None
    h, mi = int(m.group(1)), int(m.group(2))
    if h > 23 or mi > 59:
        return None
    return h * 60 + mi


def check_obj(d):
    if not isinstance(d, dict):
        return "top level is not an object"
    req = {"service_id", "operator", "service_date", "capacity", "stops"}
    opt = {"reserved", "cancelled", "notes"}
    if not req <= set(d):
        return "missing required member"
    if set(d) - req - opt:
        return "unknown member"
    sid = d["service_id"]
    if not (isinstance(sid, str) and SID.fullmatch(sid)):
        return "bad service_id"
    if d["operator"] not in ("NORTHLINE", "COASTAL", "METRO") or not isinstance(d["operator"], str):
        return "bad operator"
    sd = d["service_date"]
    if not isinstance(sd, str):
        return "bad date type"
    m = DATE.fullmatch(sd)
    if not m:
        return "bad date form"
    try:
        dt = datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return "not a real date"
    if not (datetime.date(2025, 1, 1) <= dt <= datetime.date(2030, 12, 31)):
        return "date out of range"
    cap = d["capacity"]
    if not (_is_int(cap) and 50 <= cap <= 1200):
        return "bad capacity"
    if "reserved" in d:
        r = d["reserved"]
        if not (_is_int(r) and 0 <= r <= cap):
            return "bad reserved"
    stops = d["stops"]
    if not (isinstance(stops, list) and 2 <= len(stops) <= 24):
        return "bad stops array"
    codes = []
    prev_dep = None
    n = len(stops)
    for i, s in enumerate(stops):
        if not isinstance(s, dict) or set(s) != {"code", "arr", "dep", "platform"}:
            return "bad stop %d shape" % i
        c = s["code"]
        if not (isinstance(c, str) and CODE.fullmatch(c)):
            return "bad stop %d code" % i
        codes.append(c)
        p = s["platform"]
        if not (_is_int(p) and 1 <= p <= 12):
            return "bad stop %d platform" % i
        a, b = s["arr"], s["dep"]
        ta = None if a is None else _time(a)
        tb = None if b is None else _time(b)
        if a is not None and ta is None:
            return "bad stop %d arr" % i
        if b is not None and tb is None:
            return "bad stop %d dep" % i
        if i == 0:
            if a is not None or b is None:
                return "bad first stop roles"
        elif i == n - 1:
            if a is None or b is not None:
                return "bad last stop roles"
        else:
            if a is None or b is None:
                return "bad middle stop %d roles" % i
            if not (ta <= tb <= ta + 15):
                return "bad dwell at stop %d" % i
        if i > 0:
            if not (ta > prev_dep):
                return "order violated at stop %d" % i
        prev_dep = tb
    if len(set(codes)) != len(codes):
        return "duplicate stop codes"
    if "cancelled" in d:
        cx = d["cancelled"]
        if not (isinstance(cx, list) and len(cx) >= 1):
            return "bad cancelled array"
        mids = set(codes[1:-1])
        seen = set()
        for x in cx:
            if not isinstance(x, str) or x not in mids:
                return "cancelled entry not a middle stop"
            if x in seen:
                return "duplicate cancelled entry"
            seen.add(x)
    if "notes" in d:
        nt = d["notes"]
        if not (isinstance(nt, str) and len(nt) <= 200):
            return "bad notes"
    return None


def ref_verdict(raw):
    if len(raw) > 32768:
        return False, "too long"
    if raw.startswith(b"\xef\xbb\xbf"):
        return False, "BOM"
    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        return False, "bad utf-8"
    try:
        obj = json.loads(text, object_pairs_hook=_pairs, parse_constant=_const,
                         parse_float=_Num)
    except _Reject as e:
        return False, str(e)
    except ValueError as e:
        return False, "not JSON: %s" % e
    why = check_obj(obj)
    return (why is None), (why or "ok")


def has_lone_surrogate_escape(raw):
    """True if any decoded string contains an unpaired UTF-16 surrogate (section 6)."""
    try:
        obj = json.loads(raw.decode("utf-8"))
    except Exception:
        return False

    def walk(v):
        if isinstance(v, str):
            return any(0xD800 <= ord(ch) <= 0xDFFF for ch in v)
        if isinstance(v, list):
            return any(walk(x) for x in v)
        if isinstance(v, dict):
            return any(walk(k) or walk(x) for k, x in v.items())
        return False
    return walk(obj)
