"""Validator for MTR-1 sensor reading records (version 1).

accepts(raw) returns True exactly when the record is accepted by the contract.
It never raises.
"""

import calendar
import re

MAX_BYTES = 16384
_MAX_DEPTH = 64  # the schema never nests deeper than 3; anything deeper is rejected

_STATION_RE = re.compile(r"[A-Z]{2}[0-9]{1,4}")
_SENSOR_RE = re.compile(r"S[0-9]{2}")
_TIME_RE = re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})Z"
)

_UNIT_RANGES = {
    "C": (-50, 60),
    "F": (-58, 140),
    "K": (223, 333),
}

_RECORD_REQUIRED = frozenset(("station", "unit", "calibrated", "label", "readings"))
_RECORD_ALLOWED = _RECORD_REQUIRED | frozenset(("note",))
_READING_REQUIRED = frozenset(("t", "sensor", "value"))
_READING_ALLOWED = _READING_REQUIRED | frozenset(("q",))


class _Reject(Exception):
    pass


class _Num(object):
    """A JSON number, kept in lexical form so it can be checked exactly."""

    __slots__ = ("neg", "int_part", "frac_part", "exp_neg", "exp_digits")

    def __init__(self, neg, int_part, frac_part, exp_neg, exp_digits):
        self.neg = neg
        self.int_part = int_part
        self.frac_part = frac_part
        self.exp_neg = exp_neg
        self.exp_digits = exp_digits  # None when there is no exponent

    def is_int_literal(self):
        return self.frac_part == "" and self.exp_digits is None

    def scaled_hundredths(self):
        """Return the value times 100 as an exact int, or None if the value
        has more than two decimal places or its magnitude is at least 10**4
        (which is outside every unit range)."""
        full = self.int_part + self.frac_part
        stripped = full.rstrip("0")
        trailing = len(full) - len(stripped)
        mant = stripped.lstrip("0")
        if mant == "":
            return 0  # the value is zero, whatever the exponent
        exp_str = "0"
        if self.exp_digits is not None:
            exp_str = self.exp_digits.lstrip("0") or "0"
        if len(exp_str) > 7:
            # |exponent| >= 10**7 dwarfs any mantissa that fits in the record:
            # either the magnitude is enormous or there are far too many
            # decimal places.
            return None
        exp = int(exp_str)
        if self.exp_neg:
            exp = -exp
        e = exp + trailing - len(self.frac_part)  # value = mant * 10**e
        if e < -2:
            return None
        if len(mant) - 1 + e > 3:
            return None
        v = int(mant) * (10 ** (e + 2))
        return -v if self.neg else v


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
_HEX = frozenset("0123456789abcdefABCDEF")
_WS = frozenset(" \t\n\r")
_DIGITS = frozenset("0123456789")


class _Parser(object):
    """Strict RFC 8259 parser with the extra rejections of section 1.4."""

    def __init__(self, text):
        self.s = text
        self.n = len(text)
        self.i = 0

    def _ws(self):
        s, n, i = self.s, self.n, self.i
        while i < n and s[i] in _WS:
            i += 1
        self.i = i

    def _peek(self):
        if self.i < self.n:
            return self.s[self.i]
        return ""

    def document(self):
        self._ws()
        v = self._value(0)
        self._ws()
        if self.i != self.n:
            raise _Reject()
        return v

    def _value(self, depth):
        if depth > _MAX_DEPTH:
            raise _Reject()
        c = self._peek()
        if c == "{":
            return self._object(depth + 1)
        if c == "[":
            return self._array(depth + 1)
        if c == '"':
            return self._string()
        if c == "-" or c in _DIGITS:
            return self._number()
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

    def _object(self, depth):
        self.i += 1
        result = {}
        self._ws()
        if self._peek() == "}":
            self.i += 1
            return result
        while True:
            self._ws()
            if self._peek() != '"':
                raise _Reject()
            key = self._string()
            self._ws()
            if self._peek() != ":":
                raise _Reject()
            self.i += 1
            self._ws()
            val = self._value(depth)
            if key in result:
                raise _Reject()  # duplicate member name
            result[key] = val
            self._ws()
            c = self._peek()
            if c == ",":
                self.i += 1
                continue
            if c == "}":
                self.i += 1
                return result
            raise _Reject()

    def _array(self, depth):
        self.i += 1
        result = []
        self._ws()
        if self._peek() == "]":
            self.i += 1
            return result
        while True:
            self._ws()
            result.append(self._value(depth))
            self._ws()
            c = self._peek()
            if c == ",":
                self.i += 1
                continue
            if c == "]":
                self.i += 1
                return result
            raise _Reject()

    def _hex4(self, j):
        h = self.s[j:j + 4]
        if len(h) != 4:
            raise _Reject()
        for ch in h:
            if ch not in _HEX:
                raise _Reject()
        return int(h, 16)

    def _string(self):
        s, n = self.s, self.n
        i = self.i + 1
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
                if e in _ESCAPES:
                    out.append(_ESCAPES[e])
                    i += 1
                elif e == "u":
                    cp = self._hex4(i + 1)
                    i += 5
                    if 0xD800 <= cp <= 0xDBFF:
                        if s.startswith("\\u", i):
                            lo = self._hex4(i + 2)
                            if 0xDC00 <= lo <= 0xDFFF:
                                cp = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00)
                                i += 6
                            else:
                                raise _Reject()  # high surrogate without low
                        else:
                            raise _Reject()  # high surrogate without low
                    elif 0xDC00 <= cp <= 0xDFFF:
                        raise _Reject()  # lone low surrogate
                    out.append(chr(cp))
                else:
                    raise _Reject()
            elif ord(c) < 0x20:
                raise _Reject()  # unescaped control character
            else:
                out.append(c)
                i += 1

    def _number(self):
        s, n = self.s, self.n
        i = self.i
        neg = False
        if s[i] == "-":
            neg = True
            i += 1
        if i >= n:
            raise _Reject()
        if s[i] == "0":
            int_part = "0"
            i += 1
        elif "1" <= s[i] <= "9":
            j = i
            while i < n and s[i] in _DIGITS:
                i += 1
            int_part = s[j:i]
        else:
            raise _Reject()
        frac = ""
        if i < n and s[i] == ".":
            i += 1
            j = i
            while i < n and s[i] in _DIGITS:
                i += 1
            if i == j:
                raise _Reject()
            frac = s[j:i]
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
        return _Num(neg, int_part, frac, exp_neg, exp_digits)


def _parse_time(t):
    """Return seconds since the epoch for a valid timestamp, else None."""
    if type(t) is not str:
        return None
    m = _TIME_RE.fullmatch(t)
    if m is None:
        return None
    year, month, day, hour, minute, second = (int(g) for g in m.groups())
    if not 2000 <= year <= 2099:
        return None
    if not 1 <= month <= 12:
        return None
    if not 1 <= day <= calendar.monthrange(year, month)[1]:
        return None
    if not (0 <= hour <= 23 and 0 <= minute <= 59 and 0 <= second <= 59):
        return None
    return calendar.timegm((year, month, day, hour, minute, second, 0, 0, 0))


def _check(doc):
    # Section 2: the record object.
    if type(doc) is not dict:
        return False
    keys = set(doc)
    if not _RECORD_REQUIRED <= keys or not keys <= _RECORD_ALLOWED:
        return False

    station = doc["station"]
    if type(station) is not str or _STATION_RE.fullmatch(station) is None:
        return False

    unit = doc["unit"]
    if type(unit) is not str or unit not in _UNIT_RANGES:
        return False

    calibrated = doc["calibrated"]
    if type(calibrated) is not bool:
        return False

    label = doc["label"]
    if type(label) is not str or not 1 <= len(label) <= 16:
        return False

    if "note" in doc and type(doc["note"]) is not str:
        return False

    readings = doc["readings"]
    if type(readings) is not list or not 1 <= len(readings) <= 50:
        return False

    lo, hi = _UNIT_RANGES[unit]
    lo100, hi100 = lo * 100, hi * 100

    # Section 3: each reading.
    times = []
    sweeps = {}
    for r in readings:
        if type(r) is not dict:
            return False
        rkeys = set(r)
        if not _READING_REQUIRED <= rkeys or not rkeys <= _READING_ALLOWED:
            return False

        ts = _parse_time(r["t"])
        if ts is None:
            return False

        sensor = r["sensor"]
        if type(sensor) is not str or _SENSOR_RE.fullmatch(sensor) is None:
            return False

        value = r["value"]
        if type(value) is not _Num:
            return False
        cents = value.scaled_hundredths()
        if cents is None or not lo100 <= cents <= hi100:
            return False

        q_val = None
        if "q" in r:
            q = r["q"]
            if type(q) is not _Num or not q.is_int_literal():
                return False
            if q.int_part not in ("0", "1", "2", "3"):
                return False
            q_val = int(q.int_part)
            if q.neg and q_val != 0:
                return False

        # 4.4
        if not calibrated and q_val != 0:
            return False

        # 4.2: within one sweep (same clock minute), sensors are unique.
        minute_key = r["t"][:16]
        seen = sweeps.setdefault(minute_key, set())
        if sensor in seen:
            return False
        seen.add(sensor)

        times.append(ts)

    # 4.1: chronological (non-decreasing) order.
    for a, b in zip(times, times[1:]):
        if b < a:
            return False

    # 4.3: span from first to last at most 86400 seconds.
    if times[-1] - times[0] > 86400:
        return False

    return True


def accepts(raw):
    try:
        if isinstance(raw, (bytearray, memoryview)):
            raw = bytes(raw)
        if not isinstance(raw, bytes):
            return False
        # 1.1
        if len(raw) > MAX_BYTES:
            return False
        # 1.2
        if raw.startswith(b"\xef\xbb\xbf"):
            return False
        try:
            text = raw.decode("utf-8", "strict")
        except UnicodeDecodeError:
            return False
        # 1.3, 1.4
        try:
            doc = _Parser(text).document()
        except _Reject:
            return False
        return bool(_check(doc))
    except Exception:
        return False
