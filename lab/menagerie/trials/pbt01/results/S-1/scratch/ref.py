"""Independent reference verifier for CONTRACT.md (GEN-03), on raw bytes.

ref_verdict(raw: bytes) -> (bool, reason)
"""
import datetime
import json
import re


class _Float:
    """Marker for a JSON number written with a fraction or exponent."""
    __slots__ = ("text",)

    def __init__(self, text):
        self.text = text


class _Bad(Exception):
    pass


def _pairs(pairs):
    seen = set()
    for k, _ in pairs:
        if k in seen:
            raise _Bad("duplicate member name %r" % k)
        seen.add(k)
    return dict(pairs)


def _const(name):
    raise _Bad("non-JSON constant %s" % name)


def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


TIME = re.compile(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]")
CODE = re.compile(r"[A-Z]{3}")
SID = re.compile(r"[A-Z]{2}[0-9]{4}")
DATE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")


def minutes(t):
    return int(t[:2]) * 60 + int(t[3:])


def check_record(obj):
    if not isinstance(obj, dict):
        return False, "not an object"
    req = {"service_id", "operator", "service_date", "capacity", "stops"}
    opt = {"reserved", "cancelled", "notes"}
    keys = set(obj)
    if not req <= keys:
        return False, "missing %s" % sorted(req - keys)
    if keys - req - opt:
        return False, "extra %s" % sorted(keys - req - opt)
    sid = obj["service_id"]
    if not (isinstance(sid, str) and SID.fullmatch(sid)):
        return False, "service_id"
    if obj["operator"] not in ("NORTHLINE", "COASTAL", "METRO") or not isinstance(obj["operator"], str):
        return False, "operator"
    d = obj["service_date"]
    if not (isinstance(d, str) and DATE.fullmatch(d)):
        return False, "service_date form"
    y, m, dd = (int(x) for x in DATE.fullmatch(d).groups())
    try:
        datetime.date(y, m, dd)
    except ValueError:
        return False, "service_date not a real date"
    if not ("2025-01-01" <= d <= "2030-12-31"):
        return False, "service_date range"
    cap = obj["capacity"]
    if not (is_int(cap) and 50 <= cap <= 1200):
        return False, "capacity"
    if "reserved" in obj:
        r = obj["reserved"]
        if not (is_int(r) and 0 <= r <= cap):
            return False, "reserved"
    stops = obj["stops"]
    if not (isinstance(stops, list) and 2 <= len(stops) <= 24):
        return False, "stops array"
    codes = []
    n = len(stops)
    for i, s in enumerate(stops):
        if not isinstance(s, dict) or set(s) != {"code", "arr", "dep", "platform"}:
            return False, "stop %d shape" % i
        if not (isinstance(s["code"], str) and CODE.fullmatch(s["code"])):
            return False, "stop %d code" % i
        codes.append(s["code"])
        for f in ("arr", "dep"):
            v = s[f]
            if v is not None and not (isinstance(v, str) and TIME.fullmatch(v)):
                return False, "stop %d %s" % (i, f)
        if not (is_int(s["platform"]) and 1 <= s["platform"] <= 12):
            return False, "stop %d platform" % i
        a, b = s["arr"], s["dep"]
        if i == 0:
            if not (a is None and b is not None):
                return False, "first stop roles"
        elif i == n - 1:
            if not (a is not None and b is None):
                return False, "last stop roles"
        else:
            if a is None or b is None:
                return False, "middle stop %d roles" % i
            if not (minutes(a) <= minutes(b) <= minutes(a) + 15):
                return False, "middle stop %d dwell" % i
        if i > 0:
            prev = stops[i - 1]["dep"]
            if not (minutes(a) > minutes(prev)):
                return False, "order at stop %d" % i
    if len(set(codes)) != len(codes):
        return False, "duplicate codes"
    if "cancelled" in obj:
        c = obj["cancelled"]
        if not (isinstance(c, list) and len(c) >= 1):
            return False, "cancelled array"
        if not all(isinstance(x, str) for x in c):
            return False, "cancelled item type"
        if len(set(c)) != len(c):
            return False, "cancelled duplicates"
        mid = set(codes[1:-1])
        if not all(x in mid for x in c):
            return False, "cancelled not a middle code"
    if "notes" in obj:
        nt = obj["notes"]
        if not (isinstance(nt, str) and len(nt) <= 200):
            return False, "notes"
    return True, "ok"


def _has_float(v):
    if isinstance(v, _Float):
        return True
    if isinstance(v, dict):
        return any(_has_float(x) for x in v.values())
    if isinstance(v, list):
        return any(_has_float(x) for x in v)
    return False


def _floats_to_values(v):
    """Replace fraction/exponent numbers by a sentinel that fails every integer test."""
    if isinstance(v, _Float):
        return v  # not an int, not a str, not None: fails every typed rule
    if isinstance(v, dict):
        return {k: _floats_to_values(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_floats_to_values(x) for x in v]
    return v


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
                         parse_float=_Float)
    except _Bad as e:
        return False, str(e)
    except (ValueError, RecursionError) as e:
        return False, "json: %s" % e
    return check_record(obj)


if __name__ == "__main__":
    import pathlib
    import sys
    for p in sys.argv[1:]:
        print(p, ref_verdict(pathlib.Path(p).read_bytes()))
