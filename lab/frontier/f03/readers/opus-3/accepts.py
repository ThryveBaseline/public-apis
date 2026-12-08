"""Validator for MTR-1 sensor reading records, version 1.

``accepts(raw)`` returns True exactly when the raw bytes form a record that
satisfies every rule of the MTR-1 contract, and False otherwise.  It never
raises.
"""

import calendar
import re

__all__ = ["accepts"]

_MAX_BYTES = 16384
# Any valid record nests at most three levels deep (object > array > object),
# so a much deeper document can be rejected without parsing it further.
_MAX_DEPTH = 64

_UTF8_BOM = b"\xef\xbb\xbf"
_JSON_WS = " \t\n\r"

# RFC 8259 number grammar, ASCII digits only.
_NUMBER_RE = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")
_NUMBER_PARTS_RE = re.compile(
    r"(-?)(0|[1-9][0-9]*)(?:\.([0-9]+))?(?:[eE]([+-]?)([0-9]+))?"
)
_HEX4_RE = re.compile(r"[0-9A-Fa-f]{4}")
# Run of string characters that need no special handling.
_STRING_CHUNK_RE = re.compile(r'[^"\\\x00-\x1f]*')

_STATION_RE = re.compile(r"[A-Z]{2}[0-9]{1,4}")
_SENSOR_RE = re.compile(r"S[0-9]{2}")
_TIME_RE = re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})Z"
)

_ESCAPES = {
    '"': '"',
    "\\": "\\",
    "/": "/",
    "b": "\b",
    "f": "\f",
    "n": "\n",
    "r": "\r",
    "t": "\t",
}

_RECORD_REQUIRED = frozenset(("station", "unit", "calibrated", "label", "readings"))
_RECORD_ALLOWED = _RECORD_REQUIRED | frozenset(("note",))
_READING_REQUIRED = frozenset(("t", "sensor", "value"))
_READING_ALLOWED = _READING_REQUIRED | frozenset(("q",))

# Inclusive value ranges per unit, in hundredths.
_RANGES_CENTS = {
    "C": (-5000, 6000),
    "F": (-5800, 14000),
    "K": (22300, 33300),
}


class _Reject(Exception):
    """Raised internally when the input is not acceptable."""


class _Number(object):
    """A JSON number, kept as its exact source lexeme."""

    __slots__ = ("lexeme",)

    def __init__(self, lexeme):
        self.lexeme = lexeme


class _Null(object):
    __slots__ = ()


_NULL = _Null()


class _Parser(object):
    """Strict RFC 8259 parser with the extra rejections of MTR-1 section 1.4."""

    def __init__(self, text):
        self.s = text
        self.n = len(text)
        self.i = 0

    def skip_ws(self):
        s, n, i = self.s, self.n, self.i
        while i < n and s[i] in _JSON_WS:
            i += 1
        self.i = i

    def document(self):
        self.skip_ws()
        value = self.value(0)
        self.skip_ws()
        if self.i != self.n:
            raise _Reject()
        return value

    def value(self, depth):
        if self.i >= self.n:
            raise _Reject()
        c = self.s[self.i]
        if c == "{":
            return self.obj(depth + 1)
        if c == "[":
            return self.arr(depth + 1)
        if c == '"':
            return self.string()
        if c == "t":
            self.literal("true")
            return True
        if c == "f":
            self.literal("false")
            return False
        if c == "n":
            self.literal("null")
            return _NULL
        # Anything else must be a number; NaN, Infinity and -Infinity fail here.
        m = _NUMBER_RE.match(self.s, self.i)
        if m is None:
            raise _Reject()
        self.i = m.end()
        return _Number(m.group())

    def literal(self, word):
        if not self.s.startswith(word, self.i):
            raise _Reject()
        self.i += len(word)

    def obj(self, depth):
        if depth > _MAX_DEPTH:
            raise _Reject()
        self.i += 1  # '{'
        result = {}
        self.skip_ws()
        if self.i < self.n and self.s[self.i] == "}":
            self.i += 1
            return result
        while True:
            if self.i >= self.n or self.s[self.i] != '"':
                raise _Reject()
            key = self.string()
            if key in result:
                raise _Reject()  # duplicate member name
            self.skip_ws()
            if self.i >= self.n or self.s[self.i] != ":":
                raise _Reject()
            self.i += 1
            self.skip_ws()
            result[key] = self.value(depth)
            self.skip_ws()
            if self.i >= self.n:
                raise _Reject()
            c = self.s[self.i]
            self.i += 1
            if c == ",":
                self.skip_ws()
                continue
            if c == "}":
                return result
            raise _Reject()

    def arr(self, depth):
        if depth > _MAX_DEPTH:
            raise _Reject()
        self.i += 1  # '['
        result = []
        self.skip_ws()
        if self.i < self.n and self.s[self.i] == "]":
            self.i += 1
            return result
        while True:
            result.append(self.value(depth))
            self.skip_ws()
            if self.i >= self.n:
                raise _Reject()
            c = self.s[self.i]
            self.i += 1
            if c == ",":
                self.skip_ws()
                continue
            if c == "]":
                return result
            raise _Reject()

    def hex4(self, i):
        m = _HEX4_RE.match(self.s, i)
        if m is None:
            raise _Reject()
        return int(m.group(), 16), i + 4

    def string(self):
        s, n = self.s, self.n
        i = self.i + 1  # opening quote
        parts = []
        while True:
            m = _STRING_CHUNK_RE.match(s, i)
            parts.append(m.group())
            i = m.end()
            if i >= n:
                raise _Reject()  # unterminated string
            c = s[i]
            if c == '"':
                self.i = i + 1
                return "".join(parts)
            if c != "\\":
                raise _Reject()  # unescaped control character
            i += 1
            if i >= n:
                raise _Reject()
            e = s[i]
            if e == "u":
                cp, i = self.hex4(i + 1)
                if 0xD800 <= cp <= 0xDBFF:
                    # High surrogate: must be followed by a low-surrogate escape.
                    if not s.startswith("\\u", i):
                        raise _Reject()
                    lo, i = self.hex4(i + 2)
                    if not 0xDC00 <= lo <= 0xDFFF:
                        raise _Reject()
                    cp = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00)
                elif 0xDC00 <= cp <= 0xDFFF:
                    raise _Reject()  # lone low surrogate
                parts.append(chr(cp))
            elif e in _ESCAPES:
                parts.append(_ESCAPES[e])
                i += 1
            else:
                raise _Reject()


def _value_cents(lexeme):
    """Return the number times 100 as an exact int, or None.

    None means the number has more than two decimal places, or its magnitude
    is at least 10000 (outside every unit's range).  The decision is made on
    the exact decimal value of the literal, so trailing zeros in the fraction
    and exponents are allowed.
    """
    m = _NUMBER_PARTS_RE.fullmatch(lexeme)
    if m is None:
        return None
    sign, int_part, frac, exp_sign, exp_digits = m.groups()
    frac = frac or ""
    digits = (int_part + frac).lstrip("0")
    if not digits:
        return 0
    significant = digits.rstrip("0")
    trailing_zeros = len(digits) - len(significant)
    exp_digits = (exp_digits or "").lstrip("0")
    if len(exp_digits) > 9:
        # |exponent| >= 10**9 with a non-zero significand: the value is either
        # astronomically large or needs far more than two decimal places.
        return None
    exp = int(exp_digits) if exp_digits else 0
    if exp_sign == "-":
        exp = -exp
    # value == int(significant) * 10**scale, significant has no trailing zero.
    scale = exp - len(frac) + trailing_zeros
    if scale < -2:
        return None  # more than two decimal places
    if len(significant) + scale > 4:
        return None  # |value| >= 10**4
    cents = int(significant) * 10 ** (scale + 2)
    return -cents if sign == "-" else cents


def _parse_time(text):
    """Return seconds since the epoch for a valid MTR-1 timestamp, or None."""
    m = _TIME_RE.fullmatch(text)
    if m is None:
        return None
    year, month, day, hour, minute, second = (int(g) for g in m.groups())
    if not 2000 <= year <= 2099:
        return None
    if not 1 <= month <= 12:
        return None
    if not 1 <= day <= calendar.monthrange(year, month)[1]:
        return None
    if hour > 23 or minute > 59 or second > 59:
        return None
    return calendar.timegm((year, month, day, hour, minute, second, 0, 0, 0))


def _is_str(x):
    return type(x) is str


def _check_record(doc):
    if type(doc) is not dict:
        return False
    keys = frozenset(doc)
    if not _RECORD_REQUIRED <= keys or not keys <= _RECORD_ALLOWED:
        return False

    station = doc["station"]
    if not _is_str(station) or _STATION_RE.fullmatch(station) is None:
        return False

    unit = doc["unit"]
    if not _is_str(unit) or unit not in _RANGES_CENTS:
        return False
    low, high = _RANGES_CENTS[unit]

    calibrated = doc["calibrated"]
    if type(calibrated) is not bool:
        return False

    label = doc["label"]
    if not _is_str(label) or not 1 <= len(label) <= 16:
        return False

    if "note" in doc and not _is_str(doc["note"]):
        return False

    readings = doc["readings"]
    if type(readings) is not list or not 1 <= len(readings) <= 50:
        return False

    times = []
    sensors_by_minute = {}
    for reading in readings:
        if type(reading) is not dict:
            return False
        rkeys = frozenset(reading)
        if not _READING_REQUIRED <= rkeys or not rkeys <= _READING_ALLOWED:
            return False

        t = reading["t"]
        if not _is_str(t):
            return False
        when = _parse_time(t)
        if when is None:
            return False

        sensor = reading["sensor"]
        if not _is_str(sensor) or _SENSOR_RE.fullmatch(sensor) is None:
            return False

        value = reading["value"]
        if type(value) is not _Number:
            return False
        cents = _value_cents(value.lexeme)
        if cents is None or not low <= cents <= high:
            return False

        if "q" in reading:
            q = reading["q"]
            if type(q) is not _Number:
                return False
            # Integer literal (no fraction, no exponent) with value 0..3.
            if q.lexeme not in ("0", "1", "2", "3", "-0"):
                return False
            if not calibrated and q.lexeme not in ("0", "-0"):
                return False
        elif not calibrated:
            return False

        # 4.1: chronological (non-decreasing) order.
        if times and when < times[-1]:
            return False
        times.append(when)

        # 4.2: sensor identifiers unique within a sweep (same UTC minute).
        sweep = sensors_by_minute.setdefault(when // 60, set())
        if sensor in sweep:
            return False
        sweep.add(sensor)

    # 4.3: first to last reading spans at most 86400 seconds.
    if times[-1] - times[0] > 86400:
        return False
    return True


def accepts(raw):
    """Return True exactly when ``raw`` is an accepted MTR-1 reading record."""
    try:
        if not isinstance(raw, (bytes, bytearray, memoryview)):
            return False
        raw = bytes(raw)
        if len(raw) > _MAX_BYTES:
            return False
        if raw.startswith(_UTF8_BOM):
            return False
        try:
            text = raw.decode("utf-8", "strict")
        except UnicodeDecodeError:
            return False
        try:
            doc = _Parser(text).document()
        except _Reject:
            return False
        return bool(_check_record(doc))
    except Exception:
        return False
