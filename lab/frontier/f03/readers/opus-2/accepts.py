"""Validator for MTR-1 sensor reading records (version 1).

accepts(raw) returns True exactly when the record is accepted by the
contract, and False otherwise. It never raises.
"""

import calendar
import re

_MAX_BYTES = 16384
_MAX_DEPTH = 64  # no valid record nests deeper than 3 containers

_JSON_WS = " \t\n\r"
_HEX = set("0123456789abcdefABCDEF")
_SIMPLE_ESCAPES = {
    '"': '"',
    "\\": "\\",
    "/": "/",
    "b": "\b",
    "f": "\f",
    "n": "\n",
    "r": "\r",
    "t": "\t",
}
_NUMBER_RE = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")
_NUMBER_PARTS_RE = re.compile(
    r"(-?)(0|[1-9][0-9]*)(?:\.([0-9]+))?(?:[eE]([+-]?)([0-9]+))?"
)

_STATION_RE = re.compile(r"[A-Z]{2}[0-9]{1,4}")
_SENSOR_RE = re.compile(r"S[0-9]{2}")
_TIME_RE = re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})Z"
)

_TOP_ALLOWED = frozenset(["station", "unit", "calibrated", "label", "note", "readings"])
_TOP_REQUIRED = frozenset(["station", "unit", "calibrated", "label", "readings"])
_READING_ALLOWED = frozenset(["t", "sensor", "value", "q"])
_READING_REQUIRED = frozenset(["t", "sensor", "value"])

# Inclusive value ranges per unit, in hundredths.
_RANGES_X100 = {
    "C": (-5000, 6000),
    "F": (-5800, 14000),
    "K": (22300, 33300),
}


class _Fail(Exception):
    pass


class _Num(object):
    """A JSON number, kept as its exact literal text."""

    __slots__ = ("lit",)

    def __init__(self, lit):
        self.lit = lit


class _Parser(object):
    """Strict RFC 8259 parser with the extra rejections of section 1.4."""

    def __init__(self, text):
        self.s = text
        self.n = len(text)
        self.i = 0

    def skip_ws(self):
        s, i, n = self.s, self.i, self.n
        while i < n and s[i] in _JSON_WS:
            i += 1
        self.i = i

    def peek(self):
        if self.i >= self.n:
            raise _Fail()
        return self.s[self.i]

    def parse_document(self):
        value = self.parse_value(0)
        self.skip_ws()
        if self.i != self.n:
            raise _Fail()
        return value

    def parse_value(self, depth):
        if depth > _MAX_DEPTH:
            raise _Fail()
        self.skip_ws()
        c = self.peek()
        if c == "{":
            return self.parse_object(depth + 1)
        if c == "[":
            return self.parse_array(depth + 1)
        if c == '"':
            return self.parse_string()
        if c == "-" or "0" <= c <= "9":
            return self.parse_number()
        for lit, val in (("true", True), ("false", False), ("null", None)):
            if self.s.startswith(lit, self.i):
                self.i += len(lit)
                return val
        # Anything else, including NaN / Infinity / -Infinity, is rejected.
        raise _Fail()

    def parse_number(self):
        m = _NUMBER_RE.match(self.s, self.i)
        if m is None or m.end() == self.i:
            raise _Fail()
        self.i = m.end()
        return _Num(m.group(0))

    def parse_hex4(self, j):
        h = self.s[j:j + 4]
        if len(h) != 4 or any(ch not in _HEX for ch in h):
            raise _Fail()
        return int(h, 16)

    def parse_string(self):
        s, n = self.s, self.n
        i = self.i + 1  # skip opening quote
        out = []
        while True:
            if i >= n:
                raise _Fail()
            c = s[i]
            if c == '"':
                self.i = i + 1
                return "".join(out)
            if c == "\\":
                i += 1
                if i >= n:
                    raise _Fail()
                e = s[i]
                if e in _SIMPLE_ESCAPES:
                    out.append(_SIMPLE_ESCAPES[e])
                    i += 1
                elif e == "u":
                    cp = self.parse_hex4(i + 1)
                    i += 5
                    if 0xD800 <= cp <= 0xDBFF:
                        # A high surrogate must be followed by a low one.
                        if s[i:i + 2] != "\\u":
                            raise _Fail()
                        lo = self.parse_hex4(i + 2)
                        if not (0xDC00 <= lo <= 0xDFFF):
                            raise _Fail()
                        out.append(chr(0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00)))
                        i += 6
                    elif 0xDC00 <= cp <= 0xDFFF:
                        raise _Fail()  # unpaired low surrogate
                    else:
                        out.append(chr(cp))
                else:
                    raise _Fail()
            elif ord(c) < 0x20:
                raise _Fail()  # unescaped control character
            else:
                out.append(c)
                i += 1

    def parse_object(self, depth):
        self.i += 1  # skip '{'
        result = {}
        self.skip_ws()
        if self.peek() == "}":
            self.i += 1
            return result
        while True:
            self.skip_ws()
            if self.peek() != '"':
                raise _Fail()
            key = self.parse_string()
            self.skip_ws()
            if self.peek() != ":":
                raise _Fail()
            self.i += 1
            val = self.parse_value(depth)
            if key in result:
                raise _Fail()  # duplicate member name
            result[key] = val
            self.skip_ws()
            c = self.peek()
            if c == ",":
                self.i += 1
                continue
            if c == "}":
                self.i += 1
                return result
            raise _Fail()

    def parse_array(self, depth):
        self.i += 1  # skip '['
        result = []
        self.skip_ws()
        if self.peek() == "]":
            self.i += 1
            return result
        while True:
            result.append(self.parse_value(depth))
            self.skip_ws()
            c = self.peek()
            if c == ",":
                self.i += 1
                continue
            if c == "]":
                self.i += 1
                return result
            raise _Fail()


def _value_hundredths(lit):
    """Return the exact value of a JSON number literal times 100, as an int,
    or None if the value has more than two decimal places or is far outside
    every permitted range."""
    m = _NUMBER_PARTS_RE.fullmatch(lit)
    if m is None:
        return None
    sign, int_part, frac_part, exp_sign, exp_digits = m.groups()
    frac_part = frac_part or ""
    digits = (int_part + frac_part).lstrip("0")
    if digits == "":
        return 0  # the value is zero
    if exp_digits is None:
        exp = 0
    else:
        ed = exp_digits.lstrip("0") or "0"
        if len(ed) > 9:
            # Nonzero mantissa with a huge exponent: either far too large
            # or far too many decimal places.
            return None
        exp = int(ed)
        if exp_sign == "-":
            exp = -exp
    stripped = digits.rstrip("0")
    trailing = len(digits) - len(stripped)
    # value = int(stripped) * 10 ** (-scale)
    scale = len(frac_part) - exp - trailing
    if scale > 2:
        return None  # more than two decimal places
    if scale < -6 or len(stripped) > 12:
        return None  # magnitude far beyond any permitted range
    mantissa = int(stripped)
    result = mantissa * (10 ** (2 - scale))
    if sign == "-":
        result = -result
    return result


def _parse_time(t):
    """Return seconds since the epoch for a valid timestamp, plus the minute
    key, or None."""
    if type(t) is not str:
        return None
    m = _TIME_RE.fullmatch(t)
    if m is None:
        return None
    year, month, day, hour, minute, second = (int(g) for g in m.groups())
    if not (2000 <= year <= 2099):
        return None
    if not (1 <= month <= 12):
        return None
    if not (1 <= day <= calendar.monthrange(year, month)[1]):
        return None
    if not (0 <= hour <= 23 and 0 <= minute <= 59 and 0 <= second <= 59):
        return None
    secs = calendar.timegm((year, month, day, hour, minute, second, 0, 0, 0))
    return secs, (year, month, day, hour, minute)


def _check_record(doc):
    if type(doc) is not dict:
        return False
    keys = set(doc)
    if not keys <= _TOP_ALLOWED or not _TOP_REQUIRED <= keys:
        return False

    station = doc["station"]
    if type(station) is not str or _STATION_RE.fullmatch(station) is None:
        return False

    unit = doc["unit"]
    if type(unit) is not str or unit not in _RANGES_X100:
        return False

    calibrated = doc["calibrated"]
    if type(calibrated) is not bool:
        return False

    label = doc["label"]
    if type(label) is not str or not (1 <= len(label) <= 16):
        return False

    if "note" in doc and type(doc["note"]) is not str:
        return False

    readings = doc["readings"]
    if type(readings) is not list or not (1 <= len(readings) <= 50):
        return False

    low, high = _RANGES_X100[unit]
    times = []
    sweeps = {}
    for r in readings:
        if type(r) is not dict:
            return False
        rkeys = set(r)
        if not rkeys <= _READING_ALLOWED or not _READING_REQUIRED <= rkeys:
            return False

        parsed = _parse_time(r["t"])
        if parsed is None:
            return False
        secs, minute_key = parsed

        sensor = r["sensor"]
        if type(sensor) is not str or _SENSOR_RE.fullmatch(sensor) is None:
            return False

        value = r["value"]
        if type(value) is not _Num:
            return False
        v100 = _value_hundredths(value.lit)
        if v100 is None or not (low <= v100 <= high):
            return False

        if "q" in r:
            q = r["q"]
            if type(q) is not _Num:
                return False
            if q.lit not in ("0", "1", "2", "3", "-0"):
                return False
            q_value = int(q.lit)
        else:
            q_value = None

        # 4.4
        if calibrated is False and q_value != 0:
            return False

        # 4.2: sensor identifiers unique within a sweep (same clock minute).
        seen = sweeps.setdefault(minute_key, set())
        if sensor in seen:
            return False
        seen.add(sensor)

        times.append(secs)

    # 4.1: chronological (non-decreasing) order.
    for a, b in zip(times, times[1:]):
        if b < a:
            return False

    # 4.3: span from first to last at most 86400 seconds.
    if times[-1] - times[0] > 86400:
        return False

    return True


def _accepts(raw):
    if isinstance(raw, (bytearray, memoryview)):
        raw = bytes(raw)
    if type(raw) is not bytes:
        return False
    # 1.1
    if len(raw) > _MAX_BYTES:
        return False
    # 1.2
    if raw.startswith(b"\xef\xbb\xbf"):
        return False
    try:
        text = raw.decode("utf-8", "strict")
    except UnicodeDecodeError:
        return False
    # 1.3 / 1.4
    try:
        doc = _Parser(text).parse_document()
    except _Fail:
        return False
    # 2-4
    return _check_record(doc)


def accepts(raw: bytes) -> bool:
    try:
        return bool(_accepts(raw))
    except Exception:
        return False
