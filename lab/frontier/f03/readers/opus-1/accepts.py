"""Validator for MTR-1 sensor reading records, version 1.

accepts(raw: bytes) -> bool returns True exactly when the record satisfies
every rule of the contract. It never raises.
"""

import calendar
import re

__all__ = ["accepts"]

_MAX_BYTES = 16384
# No legal record nests containers deeper than 3 levels (object, array,
# object), so anything much deeper is rejected without parsing further.
_MAX_DEPTH = 64

_WS = frozenset(" \t\n\r")  # RFC 8259 insignificant whitespace
_DIGITS = frozenset("0123456789")
_HEX = frozenset("0123456789abcdefABCDEF")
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

_STATION_RE = re.compile(r"[A-Z]{2}[0-9]{1,4}")
_SENSOR_RE = re.compile(r"S[0-9]{2}")
_T_RE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})Z")

# Inclusive ranges in hundredths of a unit.
_RANGES = {
    "C": (-5000, 6000),
    "F": (-5800, 14000),
    "K": (22300, 33300),
}

_TOP_REQUIRED = frozenset(["station", "unit", "calibrated", "label", "readings"])
_TOP_ALLOWED = _TOP_REQUIRED | frozenset(["note"])
_READING_REQUIRED = frozenset(["t", "sensor", "value"])
_READING_ALLOWED = _READING_REQUIRED | frozenset(["q"])


class _Reject(Exception):
    pass


class _Number(object):
    """A JSON number kept as its lexical parts."""

    __slots__ = ("neg", "int_digits", "frac_digits", "exp_neg", "exp_digits")

    def __init__(self, neg, int_digits, frac_digits, exp_neg, exp_digits):
        self.neg = neg                  # bool
        self.int_digits = int_digits    # str, non-empty
        self.frac_digits = frac_digits  # str or None
        self.exp_neg = exp_neg          # bool
        self.exp_digits = exp_digits    # str or None


class _Parser(object):
    """Strict RFC 8259 parser with the extra rejections of section 1.4."""

    def __init__(self, text):
        self.s = text
        self.n = len(text)
        self.i = 0

    def skip_ws(self):
        s, n, i = self.s, self.n, self.i
        while i < n and s[i] in _WS:
            i += 1
        self.i = i

    def peek(self):
        if self.i >= self.n:
            raise _Reject()
        return self.s[self.i]

    def parse_document(self):
        self.skip_ws()
        value = self.parse_value(0)
        self.skip_ws()
        if self.i != self.n:
            raise _Reject()
        return value

    def parse_value(self, depth):
        if depth > _MAX_DEPTH:
            raise _Reject()
        c = self.peek()
        if c == "{":
            return self.parse_object(depth)
        if c == "[":
            return self.parse_array(depth)
        if c == '"':
            return self.parse_string()
        if c == "-" or c in _DIGITS:
            return self.parse_number()
        s = self.s
        if s.startswith("true", self.i):
            self.i += 4
            return True
        if s.startswith("false", self.i):
            self.i += 5
            return False
        if s.startswith("null", self.i):
            self.i += 4
            return None
        raise _Reject()

    def parse_object(self, depth):
        self.i += 1  # '{'
        result = {}
        self.skip_ws()
        if self.peek() == "}":
            self.i += 1
            return result
        while True:
            if self.peek() != '"':
                raise _Reject()
            name = self.parse_string()
            self.skip_ws()
            if self.peek() != ":":
                raise _Reject()
            self.i += 1
            self.skip_ws()
            value = self.parse_value(depth + 1)
            if name in result:
                raise _Reject()  # duplicate member name (1.4)
            result[name] = value
            self.skip_ws()
            c = self.peek()
            if c == ",":
                self.i += 1
                self.skip_ws()
                continue
            if c == "}":
                self.i += 1
                return result
            raise _Reject()

    def parse_array(self, depth):
        self.i += 1  # '['
        result = []
        self.skip_ws()
        if self.peek() == "]":
            self.i += 1
            return result
        while True:
            result.append(self.parse_value(depth + 1))
            self.skip_ws()
            c = self.peek()
            if c == ",":
                self.i += 1
                self.skip_ws()
                continue
            if c == "]":
                self.i += 1
                return result
            raise _Reject()

    def hex4(self, at):
        chunk = self.s[at:at + 4]
        if len(chunk) != 4:
            raise _Reject()
        for ch in chunk:
            if ch not in _HEX:
                raise _Reject()
        return int(chunk, 16)

    def parse_string(self):
        s, n = self.s, self.n
        i = self.i + 1  # skip opening quote
        out = []
        while True:
            if i >= n:
                raise _Reject()
            c = s[i]
            if c == '"':
                self.i = i + 1
                return "".join(out)
            if c == "\\":
                i += 1
                if i >= n:
                    raise _Reject()
                e = s[i]
                if e in _SIMPLE_ESCAPES:
                    out.append(_SIMPLE_ESCAPES[e])
                    i += 1
                elif e == "u":
                    cp = self.hex4(i + 1)
                    i += 5
                    if 0xD800 <= cp <= 0xDBFF:
                        if s.startswith("\\u", i):
                            lo = self.hex4(i + 2)
                            if 0xDC00 <= lo <= 0xDFFF:
                                out.append(chr(0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00)))
                                i += 6
                                continue
                        raise _Reject()  # unpaired high surrogate
                    if 0xDC00 <= cp <= 0xDFFF:
                        raise _Reject()  # unpaired low surrogate
                    out.append(chr(cp))
                else:
                    raise _Reject()
            elif ord(c) < 0x20:
                raise _Reject()  # unescaped control character
            else:
                out.append(c)
                i += 1

    def parse_number(self):
        s, n = self.s, self.n
        i = self.i
        neg = False
        if s[i] == "-":
            neg = True
            i += 1
        if i >= n:
            raise _Reject()
        if s[i] == "0":
            int_digits = "0"
            i += 1
        elif s[i] in _DIGITS:
            j = i
            while i < n and s[i] in _DIGITS:
                i += 1
            int_digits = s[j:i]
        else:
            raise _Reject()
        frac_digits = None
        if i < n and s[i] == ".":
            i += 1
            j = i
            while i < n and s[i] in _DIGITS:
                i += 1
            if i == j:
                raise _Reject()
            frac_digits = s[j:i]
        exp_neg = False
        exp_digits = None
        if i < n and s[i] in "eE":
            i += 1
            if i < n and s[i] in "+-":
                exp_neg = s[i] == "-"
                i += 1
            j = i
            while i < n and s[i] in _DIGITS:
                i += 1
            if i == j:
                raise _Reject()
            exp_digits = s[j:i]
        self.i = i
        return _Number(neg, int_digits, frac_digits, exp_neg, exp_digits)


def _value_hundredths(num):
    """Return the number times 100 as an int if its exact value has at most
    two decimal places and a magnitude small enough to matter; else None."""
    frac = num.frac_digits or ""
    digits = num.int_digits + frac
    e = -len(frac)
    if num.exp_digits is not None:
        ed = num.exp_digits.lstrip("0")
        if len(ed) > 30:
            ev = 10 ** 31  # astronomically large; behaves like any huge exponent
        else:
            ev = int(ed) if ed else 0
        e += -ev if num.exp_neg else ev
    digits = digits.lstrip("0")
    if not digits:
        return 0
    stripped = digits.rstrip("0")
    e += len(digits) - len(stripped)
    digits = stripped
    if e < -2:
        return None  # more than two decimal places
    if len(digits) - 1 + e > 6:
        return None  # magnitude >= 10**7, outside every range
    v = int(digits) * 10 ** (e + 2)
    return -v if num.neg else v


def _q_value(q):
    """Return the integer value of a valid quality flag, else None."""
    if not isinstance(q, _Number):
        return None
    if q.frac_digits is not None or q.exp_digits is not None:
        return None
    if q.int_digits not in ("0", "1", "2", "3"):
        return None
    if q.neg and q.int_digits != "0":
        return None
    return int(q.int_digits)


def _check_reading(r, lo, hi, calibrated):
    if not isinstance(r, dict):
        return None
    keys = set(r)
    if not (_READING_REQUIRED <= keys <= _READING_ALLOWED):
        return None

    t = r["t"]
    if not isinstance(t, str):
        return None
    m = _T_RE.fullmatch(t)
    if m is None:
        return None
    year, month, day, hour, minute, second = (int(g) for g in m.groups())
    if not (2000 <= year <= 2099):
        return None
    if not (1 <= month <= 12):
        return None
    if not (1 <= day <= calendar.monthrange(year, month)[1]):
        return None
    if hour > 23 or minute > 59 or second > 59:
        return None
    epoch = calendar.timegm((year, month, day, hour, minute, second, 0, 0, 0))

    sensor = r["sensor"]
    if not isinstance(sensor, str) or _SENSOR_RE.fullmatch(sensor) is None:
        return None

    value = r["value"]
    if not isinstance(value, _Number):
        return None
    v100 = _value_hundredths(value)
    if v100 is None or not (lo <= v100 <= hi):
        return None

    if "q" in r:
        qv = _q_value(r["q"])
        if qv is None:
            return None
        if calibrated is False and qv != 0:
            return None
    elif calibrated is False:
        return None

    return (epoch, epoch // 60, sensor)


def _check_record(doc):
    if not isinstance(doc, dict):
        return False
    keys = set(doc)
    if not (_TOP_REQUIRED <= keys <= _TOP_ALLOWED):
        return False

    station = doc["station"]
    if not isinstance(station, str) or _STATION_RE.fullmatch(station) is None:
        return False

    unit = doc["unit"]
    if not isinstance(unit, str) or unit not in _RANGES:
        return False

    calibrated = doc["calibrated"]
    if calibrated is not True and calibrated is not False:
        return False

    label = doc["label"]
    if not isinstance(label, str) or not (1 <= len(label) <= 16):
        return False

    if "note" in doc and not isinstance(doc["note"], str):
        return False

    readings = doc["readings"]
    if not isinstance(readings, list) or not (1 <= len(readings) <= 50):
        return False

    lo, hi = _RANGES[unit]
    parsed = []
    for r in readings:
        item = _check_reading(r, lo, hi, calibrated)
        if item is None:
            return False
        parsed.append(item)

    # 4.1 chronological (non-decreasing) order
    for prev, cur in zip(parsed, parsed[1:]):
        if cur[0] < prev[0]:
            return False

    # 4.3 span at most 86400 seconds
    if parsed[-1][0] - parsed[0][0] > 86400:
        return False

    # 4.2 sensor identifiers unique within each sweep (same clock minute)
    seen = set()
    for _epoch, minute_key, sensor in parsed:
        key = (minute_key, sensor)
        if key in seen:
            return False
        seen.add(key)

    return True


def _accepts(raw):
    if not isinstance(raw, (bytes, bytearray, memoryview)):
        return False
    data = bytes(raw)
    if len(data) > _MAX_BYTES:
        return False
    if data.startswith(b"\xef\xbb\xbf"):
        return False
    try:
        text = data.decode("utf-8", "strict")
    except UnicodeDecodeError:
        return False
    try:
        doc = _Parser(text).parse_document()
    except _Reject:
        return False
    return _check_record(doc)


def accepts(raw: bytes) -> bool:
    try:
        return bool(_accepts(raw))
    except Exception:
        return False
