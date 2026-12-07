"""Independent second oracle, used only by selfcheck.py to cross-check
oracle.py. Written differently on purpose: stdlib json with hooks, regular
expressions (fullmatch, ASCII classes) and datetime.date for calendar rules.
"""
import datetime
import json
import re

SID = re.compile(r"[A-Z]{2}[0-9]{4}")
CODE = re.compile(r"[A-Z]{3}")
TIME = re.compile(r"([01][0-9]|2[0-3]):([0-5][0-9])")
DATE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")


class _Bad(Exception):
    pass


def _pairs(pairs):
    names = [k for k, _ in pairs]
    if len(names) != len(set(names)):
        raise _Bad("duplicate")
    return dict(pairs)


def _const(name):
    raise _Bad(name)


def _int(v, lo, hi):
    if not (isinstance(v, tuple) and v[0] == "int"):
        return False
    s = v[1].lstrip("-")
    if len(s) > 9:
        return False
    return lo <= int(v[1]) <= hi


def verify(raw):
    if len(raw) > 32768 or raw[:3] == b"\xef\xbb\xbf":
        return False
    try:
        text = raw.decode("utf-8")
        d = json.loads(text, object_pairs_hook=_pairs, parse_constant=_const,
                       parse_int=lambda s: ("int", s), parse_float=lambda s: ("float", s))
    except (ValueError, RecursionError, _Bad):
        return False
    try:
        return _record(d)
    except _Bad:
        return False


def _record(d):
    if type(d) is not dict:
        return False
    keys = set(d)
    if not {"service_id", "operator", "service_date", "capacity", "stops"} <= keys:
        return False
    if keys - {"service_id", "operator", "service_date", "capacity", "stops",
               "reserved", "cancelled", "notes"}:
        return False
    if not (type(d["service_id"]) is str and SID.fullmatch(d["service_id"])):
        return False
    if d["operator"] not in ("NORTHLINE", "COASTAL", "METRO") or type(d["operator"]) is not str:
        return False
    ds = d["service_date"]
    if type(ds) is not str:
        return False
    m = DATE.fullmatch(ds)
    if not m:
        return False
    try:
        day = datetime.date(int(m[1]), int(m[2]), int(m[3]))
    except ValueError:
        return False
    if not datetime.date(2025, 1, 1) <= day <= datetime.date(2030, 12, 31):
        return False
    if not _int(d["capacity"], 50, 1200):
        return False
    cap = int(d["capacity"][1])
    if "reserved" in d and not _int(d["reserved"], 0, cap):
        return False
    stops = d["stops"]
    if type(stops) is not list or not 2 <= len(stops) <= 24:
        return False
    mins = []
    for s in stops:
        if type(s) is not dict or set(s) != {"code", "arr", "dep", "platform"}:
            return False
        if not (type(s["code"]) is str and CODE.fullmatch(s["code"])):
            return False
        if not _int(s["platform"], 1, 12):
            return False
        pair = []
        for k in ("arr", "dep"):
            v = s[k]
            if v is None:
                pair.append(None)
            elif type(v) is str and TIME.fullmatch(v):
                t = TIME.fullmatch(v)
                pair.append(int(t[1]) * 60 + int(t[2]))
            else:
                return False
        mins.append(pair)
    if mins[0][0] is not None or mins[0][1] is None:
        return False
    if mins[-1][0] is None or mins[-1][1] is not None:
        return False
    for a, b in mins[1:-1]:
        if a is None or b is None or b < a or b - a > 15:
            return False
    for k in range(1, len(mins)):
        if not mins[k][0] > mins[k - 1][1]:
            return False
    codes = [s["code"] for s in stops]
    if len(set(codes)) != len(codes):
        return False
    if "cancelled" in d:
        c = d["cancelled"]
        if type(c) is not list or len(c) == 0:
            return False
        if any(type(x) is not str for x in c) or len(set(c)) != len(c):
            return False
        if not set(c) <= set(codes[1:-1]):
            return False
    if "notes" in d:
        if type(d["notes"]) is not str or len(d["notes"]) > 200:
            return False
    return True
