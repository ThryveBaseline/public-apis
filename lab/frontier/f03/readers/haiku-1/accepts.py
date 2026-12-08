"""MTR-1 sensor reading record validator (version 1).

accepts(raw) returns True only when the record satisfies every rule of the
contract. It never raises; anything unexpected yields False.
"""

import datetime
import json
import re
from decimal import Decimal

_MAX_BYTES = 16384
_TOP_KEYS = {"station", "unit", "calibrated", "label", "note", "readings"}
_TOP_REQUIRED = ("station", "unit", "calibrated", "label", "readings")
_READING_KEYS = {"t", "sensor", "value", "q"}
_READING_REQUIRED = ("t", "sensor", "value")

_STATION_RE = re.compile(r"[A-Z]{2}[0-9]{1,4}")
_TIME_RE = re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})Z"
)
_SENSOR_RE = re.compile(r"S[0-9]{2}")
_HEX4_RE = re.compile(r"[0-9A-Fa-f]{4}")

_RANGES = {
    "C": (Decimal(-50), Decimal(60)),
    "F": (Decimal(-58), Decimal(140)),
    "K": (Decimal(223), Decimal(333)),
}


class _Reject(Exception):
    pass


def _no_constant(name):
    raise _Reject("NaN/Infinity not allowed")


def _pairs_hook(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise _Reject("duplicate member name")
        obj[key] = value
    return obj


def _hex4(text, start):
    chunk = text[start:start + 4]
    if len(chunk) != 4 or not _HEX4_RE.fullmatch(chunk):
        return None
    return int(chunk, 16)


def _escapes_ok(text):
    """Reject \\u escapes that encode an unpaired surrogate."""
    i = 0
    n = len(text)
    in_str = False
    while i < n:
        c = text[i]
        if not in_str:
            if c == '"':
                in_str = True
            i += 1
        elif c == '"':
            in_str = False
            i += 1
        elif c == "\\":
            if i + 1 >= n:
                return False
            if text[i + 1] != "u":
                i += 2
                continue
            cp = _hex4(text, i + 2)
            if cp is None:
                return False
            if 0xDC00 <= cp <= 0xDFFF:
                return False
            if 0xD800 <= cp <= 0xDBFF:
                if text[i + 6:i + 8] != "\\u":
                    return False
                cp2 = _hex4(text, i + 8)
                if cp2 is None or not (0xDC00 <= cp2 <= 0xDFFF):
                    return False
                i += 12
            else:
                i += 6
        else:
            i += 1
    return True


def _parse(raw):
    if not isinstance(raw, (bytes, bytearray)):
        raise _Reject("not bytes")
    raw = bytes(raw)
    if len(raw) > _MAX_BYTES:
        raise _Reject("too long")
    if raw.startswith(b"\xef\xbb\xbf"):
        raise _Reject("BOM")
    text = raw.decode("utf-8")  # strict: invalid UTF-8 raises
    if not _escapes_ok(text):
        raise _Reject("unpaired surrogate escape")
    return json.loads(
        text,
        parse_float=Decimal,  # keep the exact literal value
        parse_int=int,
        parse_constant=_no_constant,
        object_pairs_hook=_pairs_hook,
    )


def _is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _is_number(x):
    return (_is_int(x) or isinstance(x, Decimal))


def _at_most_two_places(x):
    if _is_int(x):
        return True
    _, digits, exp = x.as_tuple()
    if not isinstance(exp, int):
        return False
    digits = list(digits)
    # Drop trailing zeros of the fraction; they do not count as places.
    while exp < 0 and digits and digits[-1] == 0:
        digits.pop()
        exp += 1
    return exp >= -2


def _parse_time(s):
    m = _TIME_RE.fullmatch(s)
    if not m:
        return None
    year, month, day, hour, minute, second = (int(g) for g in m.groups())
    if not 2000 <= year <= 2099:
        return None
    try:
        return datetime.datetime(year, month, day, hour, minute, second)
    except ValueError:
        return None


def _check_reading(r, unit):
    if not isinstance(r, dict):
        return None
    if not set(r) <= _READING_KEYS:
        return None
    if not all(k in r for k in _READING_REQUIRED):
        return None

    t_raw = r["t"]
    if not isinstance(t_raw, str):
        return None
    t = _parse_time(t_raw)
    if t is None:
        return None

    sensor = r["sensor"]
    if not (isinstance(sensor, str) and _SENSOR_RE.fullmatch(sensor)):
        return None

    value = r["value"]
    if not _is_number(value) or not _at_most_two_places(value):
        return None
    lo, hi = _RANGES[unit]
    if not (lo <= value <= hi):
        return None

    has_q = "q" in r
    if has_q:
        q = r["q"]
        if not (_is_int(q) and 0 <= q <= 3):
            return None
    return {"t": t, "sensor": sensor, "value": value, "has_q": has_q}


def _accepts(raw):
    doc = _parse(raw)
    if not isinstance(doc, dict):
        return False
    if not set(doc) <= _TOP_KEYS:
        return False
    if not all(k in doc for k in _TOP_REQUIRED):
        return False

    station = doc["station"]
    if not (isinstance(station, str) and _STATION_RE.fullmatch(station)):
        return False

    unit = doc["unit"]
    if not (isinstance(unit, str) and unit in _RANGES):
        return False

    if not isinstance(doc["calibrated"], bool):
        return False
    calibrated = doc["calibrated"]

    label = doc["label"]
    if not isinstance(label, str) or not (1 <= len(label) <= 16):
        return False

    if "note" in doc and not isinstance(doc["note"], str):
        return False

    readings_raw = doc["readings"]
    if not isinstance(readings_raw, list) or not (1 <= len(readings_raw) <= 50):
        return False

    readings = []
    for r in readings_raw:
        checked = _check_reading(r, unit)
        if checked is None:
            return False
        readings.append(checked)

    # 4.1 chronological order (equal times allowed).
    for prev, cur in zip(readings, readings[1:]):
        if cur["t"] < prev["t"]:
            return False

    # 4.3 span from first to last reading, at most 86400 seconds.
    span = (readings[-1]["t"] - readings[0]["t"]).total_seconds()
    if span > 86400:
        return False

    # 4.2 sensor identifiers unique within each sweep (same clock minute).
    sweeps = {}
    for rd in readings:
        minute = rd["t"].replace(second=0, microsecond=0)
        seen = sweeps.setdefault(minute, set())
        if rd["sensor"] in seen:
            return False
        seen.add(rd["sensor"])

    # 4.4 uncalibrated records: every reading has q and a value of zero.
    if not calibrated:
        for rd in readings:
            if not rd["has_q"]:
                return False
            if rd["value"] != 0:
                return False

    return True


def accepts(raw: bytes) -> bool:
    try:
        return _accepts(raw) is True
    except Exception:
        return False
