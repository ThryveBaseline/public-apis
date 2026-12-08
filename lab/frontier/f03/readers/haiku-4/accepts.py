import datetime
import json
import re
from decimal import Decimal

_STATION_RE = re.compile(r"[A-Z]{2}[0-9]{1,4}")
_SENSOR_RE = re.compile(r"S[0-9]{2}")
_T_RE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})Z")
_RANGES = {
    "C": (Decimal(-50), Decimal(60)),
    "F": (Decimal(-58), Decimal(140)),
    "K": (Decimal(223), Decimal(333)),
}
_TOP_KEYS = {"station", "unit", "calibrated", "label", "note", "readings"}
_REQ_TOP = {"station", "unit", "calibrated", "label", "readings"}
_READING_KEYS = {"t", "sensor", "value", "q"}
_REQ_READING = {"t", "sensor", "value"}


def _reject_constant(name):
    raise ValueError("constant not allowed: " + name)


def _pairs_hook(pairs):
    keys = [k for k, _ in pairs]
    if len(set(keys)) != len(keys):
        raise ValueError("duplicate member name")
    return dict(pairs)


def _strings_ok(obj):
    # Python's json turns a valid surrogate pair escape into one code point,
    # so any surviving surrogate code point came from an unpaired escape.
    if isinstance(obj, str):
        return not any(0xD800 <= ord(ch) <= 0xDFFF for ch in obj)
    if isinstance(obj, dict):
        return all(_strings_ok(k) and _strings_ok(v) for k, v in obj.items())
    if isinstance(obj, list):
        return all(_strings_ok(v) for v in obj)
    return True


def _decimal_places(d):
    # Counts places in the value, ignoring trailing zeros; exact, no context rounding.
    _, digits, exp = d.as_tuple()
    digits = list(digits)
    if all(x == 0 for x in digits):
        return 0
    while digits and digits[-1] == 0:
        digits.pop()
        exp += 1
    return max(0, -exp)


def _value_ok(v, unit):
    if isinstance(v, bool):
        return False
    if isinstance(v, int):
        d = Decimal(v)
    elif isinstance(v, Decimal):
        d = v
    else:
        return False
    if not d.is_finite():
        return False
    if _decimal_places(d) > 2:
        return False
    lo, hi = _RANGES[unit]
    return lo <= d <= hi


def _parse_t(s):
    m = _T_RE.fullmatch(s)
    if not m:
        return None
    y, mo, d, h, mi, se = (int(x) for x in m.groups())
    if not (2000 <= y <= 2099):
        return None
    if h > 23 or mi > 59 or se > 59:
        return None
    try:
        return datetime.datetime(y, mo, d, h, mi, se)
    except ValueError:
        return None


def _accept(raw):
    if not isinstance(raw, (bytes, bytearray)):
        return False
    raw = bytes(raw)
    if len(raw) > 16384:
        return False
    if raw.startswith(b"\xef\xbb\xbf"):
        return False
    text = raw.decode("utf-8")  # strict: rejects invalid UTF-8 and encoded surrogates
    if text.startswith("﻿"):
        return False
    doc = json.loads(
        text,
        parse_constant=_reject_constant,
        object_pairs_hook=_pairs_hook,
        parse_float=Decimal,
    )
    if not _strings_ok(doc):
        return False
    if not isinstance(doc, dict):
        return False
    keys = set(doc)
    if not (_REQ_TOP <= keys <= _TOP_KEYS):
        return False

    station = doc["station"]
    if not isinstance(station, str) or not _STATION_RE.fullmatch(station):
        return False
    unit = doc["unit"]
    if not isinstance(unit, str) or unit not in _RANGES:
        return False
    cal = doc["calibrated"]
    if not isinstance(cal, bool):
        return False
    label = doc["label"]
    if not isinstance(label, str) or not (1 <= len(label) <= 16):
        return False
    if "note" in doc and not isinstance(doc["note"], str):
        return False

    readings = doc["readings"]
    if not isinstance(readings, list) or not (1 <= len(readings) <= 50):
        return False

    parsed = []
    for r in readings:
        if not isinstance(r, dict):
            return False
        rk = set(r)
        if not (_REQ_READING <= rk <= _READING_KEYS):
            return False
        ts = r["t"]
        if not isinstance(ts, str):
            return False
        dt = _parse_t(ts)
        if dt is None:
            return False
        sensor = r["sensor"]
        if not isinstance(sensor, str) or not _SENSOR_RE.fullmatch(sensor):
            return False
        if not _value_ok(r["value"], unit):
            return False
        if "q" in r:
            q = r["q"]
            if type(q) is not int or not (0 <= q <= 3):
                return False
        if not cal:
            if "q" not in r or not (r["value"] == 0):
                return False
        parsed.append((dt, sensor))

    # 4.1 chronological (non-decreasing)
    for i in range(1, len(parsed)):
        if parsed[i][0] < parsed[i - 1][0]:
            return False

    # 4.3 span first to last <= 86400 s
    if (parsed[-1][0] - parsed[0][0]).total_seconds() > 86400:
        return False

    # 4.2 sensor unique within each sweep (same clock minute)
    seen = {}
    for dt, sensor in parsed:
        minute = dt.replace(second=0, microsecond=0)
        s = seen.setdefault(minute, set())
        if sensor in s:
            return False
        s.add(sensor)
    return True


def accepts(raw: bytes) -> bool:
    try:
        return bool(_accept(raw))
    except Exception:
        return False
