"""MTR-1 sensor reading record validator (standard library only)."""

import datetime as _datetime
import decimal as _decimal
import json as _json
import re as _re

_MAX_BYTES = 16384
_TOP_REQUIRED = frozenset(("station", "unit", "calibrated", "label", "readings"))
_TOP_ALLOWED = _TOP_REQUIRED | frozenset(("note",))
_READING_REQUIRED = frozenset(("t", "sensor", "value"))
_READING_ALLOWED = _READING_REQUIRED | frozenset(("q",))
_STATION_RE = _re.compile(r"[A-Z]{2}[0-9]{1,4}")
_TIME_RE = _re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})Z"
)
_SENSOR_RE = _re.compile(r"S[0-9]{2}")
_RANGES = {"C": (-50, 60), "F": (-58, 140), "K": (223, 333)}


class _Reject(Exception):
    pass


def _reject_constant(name):
    raise _Reject(name)


def _pairs_no_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise _Reject("duplicate member")
        result[key] = value
    return result


def _check_strings(doc):
    """Reject any string (value or key) that holds a lone surrogate."""
    stack = [doc]
    while stack:
        item = stack.pop()
        if isinstance(item, str):
            if any(0xD800 <= ord(ch) <= 0xDFFF for ch in item):
                raise _Reject("surrogate")
        elif isinstance(item, dict):
            for key, value in item.items():
                stack.append(key)
                stack.append(value)
        elif isinstance(item, list):
            stack.extend(item)


def _decimal_places(value):
    if type(value) is int:
        return 0
    if type(value) is _decimal.Decimal:
        if not value.is_finite():
            raise _Reject("non-finite")
        _, digits, exponent = value.as_tuple()
        digits = list(digits)
        if not any(digits):
            return 0
        while digits[-1] == 0:
            digits.pop()
            exponent += 1
        return max(0, -exponent)
    raise _Reject("not a number")


def _parse_time(text):
    match = _TIME_RE.fullmatch(text)
    if match is None:
        raise _Reject("time format")
    year, month, day, hour, minute, second = (int(g) for g in match.groups())
    if not 2000 <= year <= 2099:
        raise _Reject("year range")
    # datetime() rejects non-existent dates, hour > 23, minute > 59, second > 59
    return _datetime.datetime(year, month, day, hour, minute, second)


def _validate(raw):
    if not isinstance(raw, (bytes, bytearray)):
        raise _Reject("not bytes")
    raw = bytes(raw)
    if len(raw) > _MAX_BYTES:
        raise _Reject("too long")
    if raw[:3] == b"\xef\xbb\xbf":
        raise _Reject("BOM")
    text = raw.decode("utf-8")  # strict
    doc = _json.loads(
        text,
        parse_float=_decimal.Decimal,
        parse_constant=_reject_constant,
        object_pairs_hook=_pairs_no_duplicates,
    )
    _check_strings(doc)

    if type(doc) is not dict:
        raise _Reject("top level not object")
    keys = set(doc)
    if not (_TOP_REQUIRED <= keys <= _TOP_ALLOWED):
        raise _Reject("top-level members")

    station = doc["station"]
    if type(station) is not str or _STATION_RE.fullmatch(station) is None:
        raise _Reject("station")
    unit = doc["unit"]
    if type(unit) is not str or unit not in _RANGES:
        raise _Reject("unit")
    calibrated = doc["calibrated"]
    if type(calibrated) is not bool:
        raise _Reject("calibrated")
    label = doc["label"]
    if type(label) is not str or not 1 <= len(label) <= 16:
        raise _Reject("label")
    if "note" in doc and type(doc["note"]) is not str:
        raise _Reject("note")

    readings = doc["readings"]
    if type(readings) is not list or not 1 <= len(readings) <= 50:
        raise _Reject("readings count")

    lo, hi = _RANGES[unit]
    parsed = []
    for item in readings:
        if type(item) is not dict:
            raise _Reject("reading not object")
        item_keys = set(item)
        if not (_READING_REQUIRED <= item_keys <= _READING_ALLOWED):
            raise _Reject("reading members")

        when = item["t"]
        if type(when) is not str:
            raise _Reject("t type")
        when = _parse_time(when)

        sensor = item["sensor"]
        if type(sensor) is not str or _SENSOR_RE.fullmatch(sensor) is None:
            raise _Reject("sensor")

        value = item["value"]
        if _decimal_places(value) > 2:
            raise _Reject("decimal places")
        if not lo <= value <= hi:
            raise _Reject("value range")

        q = None
        if "q" in item:
            q = item["q"]
            if type(q) is not int or not 0 <= q <= 3:
                raise _Reject("q")

        parsed.append((when, sensor, q))

    # 4.4: uncalibrated records need q on every reading, and that q must be 0
    if not calibrated:
        for _, _, q in parsed:
            if q is None or q != 0:
                raise _Reject("uncalibrated")

    # 4.1: chronological order (non-decreasing)
    for prev, cur in zip(parsed, parsed[1:]):
        if cur[0] < prev[0]:
            raise _Reject("order")

    # 4.3: span at most 86400 seconds
    if (parsed[-1][0] - parsed[0][0]).total_seconds() > 86400:
        raise _Reject("span")

    # 4.2: sensor ids unique within each sweep (same UTC date, hour and minute)
    index = 0
    count = len(parsed)
    while index < count:
        minute_key = parsed[index][0].replace(second=0, microsecond=0)
        seen = set()
        while index < count and parsed[index][0].replace(second=0, microsecond=0) == minute_key:
            sensor = parsed[index][1]
            if sensor in seen:
                raise _Reject("duplicate sensor in sweep")
            seen.add(sensor)
            index += 1


def accepts(raw):
    """Return True exactly when the MTR-1 contract accepts the record bytes."""
    try:
        _validate(raw)
    except Exception:
        return False
    return True
