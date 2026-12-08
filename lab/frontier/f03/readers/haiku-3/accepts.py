"""Validator for MTR-1 sensor reading records (version 1)."""

import datetime
import json
import re
from decimal import Decimal

_MAX_BYTES = 16384

_TOP_REQUIRED = {"station", "unit", "calibrated", "label", "readings"}
_TOP_ALLOWED = _TOP_REQUIRED | {"note"}
_READING_REQUIRED = {"t", "sensor", "value"}
_READING_ALLOWED = _READING_REQUIRED | {"q"}

_STATION_RE = re.compile(r"[A-Z]{2}[0-9]{1,4}")
_SENSOR_RE = re.compile(r"S[0-9]{2}")
_T_RE = re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})Z"
)
_RANGES = {
    "C": (Decimal(-50), Decimal(60)),
    "F": (Decimal(-58), Decimal(140)),
    "K": (Decimal(223), Decimal(333)),
}


def _reject_constant(name):
    raise ValueError("non-finite constant")


def _object_no_dups(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate member name")
        obj[key] = value
    return obj


def _has_surrogate(s):
    return any("\ud800" <= ch <= "\udfff" for ch in s)


def _decimal_places(d):
    """Number of decimal places of the value, ignoring trailing zeros."""
    if d == 0:
        return 0
    t = d.as_tuple()
    digits = list(t.digits)
    exp = t.exponent
    while exp < 0 and digits and digits[-1] == 0:
        digits.pop()
        exp += 1
    return max(0, -exp)


def _is_number(v):
    if isinstance(v, bool):
        return False
    return isinstance(v, (int, Decimal))


def _parse_reading_time(text):
    m = _T_RE.fullmatch(text)
    if m is None:
        return None
    y, mo, d, h, mi, s = (int(g) for g in m.groups())
    if not (2000 <= y <= 2099):
        return None
    if h > 23 or mi > 59 or s > 59:
        return None
    try:
        return datetime.datetime(y, mo, d, h, mi, s)
    except ValueError:
        return None


def _check_reading(r):
    if not isinstance(r, dict):
        return None
    keys = set(r.keys())
    if not _READING_REQUIRED <= keys or not keys <= _READING_ALLOWED:
        return None

    ts = r["t"]
    if not isinstance(ts, str):
        return None
    when = _parse_reading_time(ts)
    if when is None:
        return None

    sensor = r["sensor"]
    if not isinstance(sensor, str) or _SENSOR_RE.fullmatch(sensor) is None:
        return None

    value = r["value"]
    if not _is_number(value):
        return None
    if _decimal_places(Decimal(value) if isinstance(value, int) else value) > 2:
        return None

    if "q" in r:
        q = r["q"]
        if isinstance(q, bool) or not isinstance(q, int):
            return None
        if not (0 <= q <= 3):
            return None

    return when, sensor, value, ("q" in r), r.get("q")


def _accepts(raw):
    if not isinstance(raw, bytes):
        return False
    if len(raw) > _MAX_BYTES:
        return False
    if raw.startswith(b"\xef\xbb\xbf"):
        return False
    text = raw.decode("utf-8")  # strict; raises on invalid UTF-8
    if text.startswith("﻿"):
        return False

    obj = json.loads(
        text,
        object_pairs_hook=_object_no_dups,
        parse_constant=_reject_constant,
        parse_float=Decimal,
    )

    if not isinstance(obj, dict):
        return False
    keys = set(obj.keys())
    if not _TOP_REQUIRED <= keys or not keys <= _TOP_ALLOWED:
        return False

    station = obj["station"]
    if not isinstance(station, str) or _STATION_RE.fullmatch(station) is None:
        return False

    unit = obj["unit"]
    if not isinstance(unit, str) or unit not in _RANGES:
        return False

    calibrated = obj["calibrated"]
    if type(calibrated) is not bool:
        return False

    label = obj["label"]
    if not isinstance(label, str) or not (1 <= len(label) <= 16):
        return False
    if _has_surrogate(label):
        return False

    if "note" in obj:
        note = obj["note"]
        if not isinstance(note, str) or _has_surrogate(note):
            return False

    readings = obj["readings"]
    if not isinstance(readings, list) or not (1 <= len(readings) <= 50):
        return False

    parsed = []
    for r in readings:
        item = _check_reading(r)
        if item is None:
            return False
        parsed.append(item)

    lo, hi = _RANGES[unit]
    for when, sensor, value, has_q, q in parsed:
        if not (lo <= value <= hi):
            return False

    # 4.1 chronological order (equal times allowed)
    times = [p[0] for p in parsed]
    for prev, cur in zip(times, times[1:]):
        if cur < prev:
            return False

    # 4.3 span from first to last reading at most 86400 seconds
    span = (times[-1] - times[0]).total_seconds()
    if span > 86400:
        return False

    # 4.2 sensor identifiers unique within each sweep (same calendar minute)
    sweeps = {}
    for when, sensor, _value, _has_q, _q in parsed:
        key = when.replace(second=0)
        seen = sweeps.setdefault(key, set())
        if sensor in seen:
            return False
        seen.add(sensor)

    # 4.4 uncalibrated records: every reading has q and value == 0
    if not calibrated:
        for _when, _sensor, value, has_q, _q in parsed:
            if not has_q or value != 0:
                return False

    return True


def accepts(raw: bytes) -> bool:
    try:
        return bool(_accepts(raw))
    except Exception:
        return False
