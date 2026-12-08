"""F-03 sealed reference for MTR-1 v1. Reading A on every planted ambiguity by default.

accepts(raw, read=None) -> bool. `read` maps an ambiguity id to "A" or "B":
  A1 range endpoints        A: inclusive            B: exclusive
  A2 sensor uniqueness      A: unique per sweep     B: unique across the record
  A3 label length unit      A: code points          B: UTF-16 code units
  A4 note present as null   A: rejected             B: accepted
  A5 chronological order    A: non-decreasing       B: strictly increasing
  A6 two decimal places     A: textual (no exponent, <= 2 digits after '.')
                            B: by value (value * 100 is an integer)
"""
import datetime
import json
import re
from decimal import Decimal, InvalidOperation

MAX = 16384
RANGES = {"C": (Decimal(-50), Decimal(60)), "F": (Decimal(-58), Decimal(140)), "K": (Decimal(223), Decimal(333))}
STATION = re.compile(r"[A-Z]{2}[0-9]{1,4}")
SENSOR = re.compile(r"S[0-9]{2}")
TIME = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})Z")


class Reject(Exception):
    pass


class Num:
    __slots__ = ("lit", "kind")

    def __init__(self, lit, kind):
        self.lit, self.kind = lit, kind


def _pairs(pairs):
    names = [k for k, _ in pairs]
    if len(names) != len(set(names)):
        raise Reject("duplicate member")
    return dict(pairs)


def _const(_):
    raise Reject("NaN/Infinity")


def _strings(v):
    if isinstance(v, str):
        yield v
    elif isinstance(v, dict):
        for k, x in v.items():
            yield k
            yield from _strings(x)
    elif isinstance(v, list):
        for x in v:
            yield from _strings(x)


def _time(s):
    if not isinstance(s, str):
        raise Reject("t type")
    m = TIME.fullmatch(s)
    if not m:
        raise Reject("t form")
    y, mo, d, h, mi, se = (int(g) for g in m.groups())
    if not 2000 <= y <= 2099:
        raise Reject("year")
    try:
        return datetime.datetime(y, mo, d, h, mi, se)
    except ValueError:
        raise Reject("date")


def check(raw, read=None):
    r = {"A1": "A", "A2": "A", "A3": "A", "A4": "A", "A5": "A", "A6": "A"}
    r.update(read or {})
    if not isinstance(raw, (bytes, bytearray)) or len(raw) > MAX:
        raise Reject("size")
    if raw.startswith(b"\xef\xbb\xbf"):
        raise Reject("BOM")
    try:
        text = bytes(raw).decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        raise Reject("utf-8")
    try:
        doc = json.loads(text, object_pairs_hook=_pairs, parse_constant=_const,
                         parse_int=lambda s: Num(s, "int"), parse_float=lambda s: Num(s, "float"))
    except Reject:
        raise
    except (ValueError, RecursionError):
        raise Reject("json")
    for s in _strings(doc):
        if any(0xD800 <= ord(c) <= 0xDFFF for c in s):
            raise Reject("unpaired surrogate")
    if not isinstance(doc, dict):
        raise Reject("top type")
    req = {"station", "unit", "calibrated", "label", "readings"}
    if not req <= set(doc) or not set(doc) <= req | {"note"}:
        raise Reject("top members")
    if not isinstance(doc["station"], str) or not STATION.fullmatch(doc["station"]):
        raise Reject("station")
    if doc["unit"] not in ("C", "F", "K") or not isinstance(doc["unit"], str):
        raise Reject("unit")
    if not isinstance(doc["calibrated"], bool):
        raise Reject("calibrated")
    lab = doc["label"]
    if not isinstance(lab, str) or not lab:
        raise Reject("label")
    n = len(lab) if r["A3"] == "A" else len(lab.encode("utf-16-le")) // 2
    if n > 16:
        raise Reject("label length")
    if "note" in doc:
        nt = doc["note"]
        if not (isinstance(nt, str) or (nt is None and r["A4"] == "B")):
            raise Reject("note")
    rs = doc["readings"]
    if not isinstance(rs, list) or not 1 <= len(rs) <= 50:
        raise Reject("readings")
    lo, hi = RANGES[doc["unit"]]
    times = []
    for x in rs:
        if not isinstance(x, dict):
            raise Reject("reading type")
        if not {"t", "sensor", "value"} <= set(x) or not set(x) <= {"t", "sensor", "value", "q"}:
            raise Reject("reading members")
        times.append(_time(x["t"]))
        if not isinstance(x["sensor"], str) or not SENSOR.fullmatch(x["sensor"]):
            raise Reject("sensor")
        v = x["value"]
        if not isinstance(v, Num):
            raise Reject("value type")
        try:
            dv = Decimal(v.lit)
        except InvalidOperation:
            raise Reject("value literal")
        if r["A6"] == "A":
            frac = v.lit.split(".", 1)[1] if "." in v.lit else ""
            if "e" in v.lit or "E" in v.lit or len(frac) > 2:
                raise Reject("decimals")
        else:
            if (dv * 100) != (dv * 100).to_integral_value():
                raise Reject("decimals")
        if r["A1"] == "A":
            ok = lo <= dv <= hi
        else:
            ok = lo < dv < hi
        if not ok:
            raise Reject("range")
        if "q" in x:
            q = x["q"]
            if not isinstance(q, Num) or q.kind != "int" or not 0 <= int(q.lit) <= 3:
                raise Reject("q")
    for a, b in zip(times, times[1:]):
        if (b < a) if r["A5"] == "A" else (b <= a):
            raise Reject("order")
    seen = set()
    for x, t in zip(rs, times):
        k = (t.strftime("%Y-%m-%dT%H:%M") if r["A2"] == "A" else "", x["sensor"])
        if k in seen:
            raise Reject("sensor unique")
        seen.add(k)
    if (times[-1] - times[0]).total_seconds() > 86400:
        raise Reject("span")
    if doc["calibrated"] is False:
        for x in rs:
            q = x.get("q")
            if not isinstance(q, Num) or q.kind != "int" or int(q.lit) != 0:
                raise Reject("calibration q")
    return True


def accepts(raw, read=None):
    try:
        return check(raw, read)
    except Reject:
        return False
