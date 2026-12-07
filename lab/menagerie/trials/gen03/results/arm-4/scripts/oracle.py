"""My own reading of CONTRACT.md, used to label probes. Not a variant."""
import datetime
import json
import re


class _Bad(Exception):
    pass


class Flt:
    def __init__(self, s):
        self.s = s


def _pairs(pairs):
    seen = set()
    for k, _ in pairs:
        if k in seen:
            raise _Bad("dup " + k)
        seen.add(k)
    return dict(pairs)


def _const(s):
    raise _Bad("const " + s)


def is_int(v):
    return type(v) is int


TIME = re.compile(r"[0-9]{2}:[0-9]{2}")


def tmin(v):
    if not isinstance(v, str) or not TIME.fullmatch(v):
        return None
    h, m = int(v[:2]), int(v[3:])
    if h > 23 or m > 59:
        return None
    return h * 60 + m


def verify(raw):
    if len(raw) > 32768:
        return False, "size"
    if raw.startswith(b"\xef\xbb\xbf"):
        return False, "bom"
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return False, "utf8"
    try:
        doc = json.loads(text, object_pairs_hook=_pairs,
                         parse_constant=_const, parse_float=Flt)
    except (ValueError, RecursionError, _Bad) as e:
        return False, "json " + str(e)[:60]
    if not isinstance(doc, dict):
        return False, "not object"
    req = {"service_id", "operator", "service_date", "capacity", "stops"}
    opt = {"reserved", "cancelled", "notes"}
    keys = set(doc)
    if not req <= keys:
        return False, "missing"
    if keys - req - opt:
        return False, "extra"
    sid = doc["service_id"]
    if not isinstance(sid, str) or not re.fullmatch(r"[A-Z]{2}[0-9]{4}", sid):
        return False, "service_id"
    if doc["operator"] not in ("NORTHLINE", "COASTAL", "METRO") or not isinstance(doc["operator"], str):
        return False, "operator"
    d = doc["service_date"]
    if not isinstance(d, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", d):
        return False, "date fmt"
    try:
        dd = datetime.date(int(d[:4]), int(d[5:7]), int(d[8:]))
    except ValueError:
        return False, "date real"
    if not (datetime.date(2025, 1, 1) <= dd <= datetime.date(2030, 12, 31)):
        return False, "date range"
    cap = doc["capacity"]
    if not is_int(cap) or not (50 <= cap <= 1200):
        return False, "capacity"
    if "reserved" in doc:
        r = doc["reserved"]
        if not is_int(r) or not (0 <= r <= cap):
            return False, "reserved"
    stops = doc["stops"]
    if not isinstance(stops, list) or not (2 <= len(stops) <= 24):
        return False, "stops len"
    codes = []
    prev_dep = None
    n = len(stops)
    for i, s in enumerate(stops):
        if not isinstance(s, dict) or set(s) != {"code", "arr", "dep", "platform"}:
            return False, "stop %d shape" % i
        c = s["code"]
        if not isinstance(c, str) or not re.fullmatch(r"[A-Z]{3}", c):
            return False, "stop %d code" % i
        if c in codes:
            return False, "stop %d dup code" % i
        codes.append(c)
        p = s["platform"]
        if not is_int(p) or not (1 <= p <= 12):
            return False, "stop %d platform" % i
        a, dp = s["arr"], s["dep"]
        if a is None:
            am = None
        else:
            am = tmin(a)
            if am is None:
                return False, "stop %d arr fmt" % i
        if dp is None:
            dm = None
        else:
            dm = tmin(dp)
            if dm is None:
                return False, "stop %d dep fmt" % i
        if i == 0:
            if am is not None or dm is None:
                return False, "first role"
        elif i == n - 1:
            if am is None or dm is not None:
                return False, "last role"
        else:
            if am is None or dm is None:
                return False, "mid role %d" % i
            if not (am <= dm and dm - am <= 15):
                return False, "dwell %d" % i
        if i > 0:
            if not (am > prev_dep):
                return False, "order %d" % i
        prev_dep = dm
    if "cancelled" in doc:
        cc = doc["cancelled"]
        if not isinstance(cc, list) or not cc:
            return False, "cancelled type"
        inner = codes[1:-1]
        seen = []
        for x in cc:
            if not isinstance(x, str) or x not in inner:
                return False, "cancelled member"
            if x in seen:
                return False, "cancelled dup"
            seen.append(x)
    if "notes" in doc:
        nt = doc["notes"]
        if not isinstance(nt, str) or len(nt) > 200:
            return False, "notes"
    return True, "ok"
