"""Examiner's own reference oracle for CONTRACT.md (GEN-03 v1).

Independent strict RFC 8259 parser (no Python json quirks), then the record
rules. Returns (ok: bool, reason: str). Numbers are kept as tagged tuples so
that 'integer' (rule 2.4) is decided on the written form.
"""
import datetime


class Invalid(Exception):
    pass


class Num:
    __slots__ = ("text", "is_int", "value")

    def __init__(self, text):
        self.text = text
        self.is_int = not any(c in text for c in ".eE")
        if self.is_int:
            digits = text.lstrip("-")
            if len(digits) > 60:
                self.value = -10 ** 60 if text.startswith("-") else 10 ** 60
            else:
                self.value = int(text)
        else:
            self.value = None

    def __repr__(self):
        return "Num(%s)" % self.text


WS = " \t\n\r"


class Parser:
    def __init__(self, s):
        self.s = s
        self.i = 0
        self.has_lone_surrogate = False

    def ws(self):
        while self.i < len(self.s) and self.s[self.i] in WS:
            self.i += 1

    def peek(self):
        return self.s[self.i] if self.i < len(self.s) else ""

    def value(self, depth=0):
        if depth > 100000:
            raise Invalid("depth")
        c = self.peek()
        if c == "{":
            return self.obj(depth)
        if c == "[":
            return self.arr(depth)
        if c == '"':
            return self.string()
        if c == "-" or ("0" <= c <= "9" and c != ""):
            return self.number()
        for lit, val in (("true", True), ("false", False), ("null", None)):
            if self.s.startswith(lit, self.i):
                self.i += len(lit)
                return val
        raise Invalid("bad value at %d" % self.i)

    def obj(self, depth):
        self.i += 1
        out = {}
        self.ws()
        if self.peek() == "}":
            self.i += 1
            return out
        while True:
            self.ws()
            if self.peek() != '"':
                raise Invalid("expected key")
            k = self.string()
            if k in out:
                raise Invalid("duplicate key %r" % k)
            self.ws()
            if self.peek() != ":":
                raise Invalid("expected colon")
            self.i += 1
            self.ws()
            out[k] = self.value(depth + 1)
            self.ws()
            c = self.peek()
            if c == ",":
                self.i += 1
                continue
            if c == "}":
                self.i += 1
                return out
            raise Invalid("expected , or }")

    def arr(self, depth):
        self.i += 1
        out = []
        self.ws()
        if self.peek() == "]":
            self.i += 1
            return out
        while True:
            self.ws()
            out.append(self.value(depth + 1))
            self.ws()
            c = self.peek()
            if c == ",":
                self.i += 1
                continue
            if c == "]":
                self.i += 1
                return out
            raise Invalid("expected , or ]")

    def string(self):
        assert self.s[self.i] == '"'
        self.i += 1
        buf = []
        units = []  # pending utf-16 handling
        s = self.s
        while True:
            if self.i >= len(s):
                raise Invalid("unterminated string")
            c = s[self.i]
            if c == '"':
                self.i += 1
                break
            if c == "\\":
                self.i += 1
                if self.i >= len(s):
                    raise Invalid("bad escape")
                e = s[self.i]
                self.i += 1
                simple = {'"': '"', "\\": "\\", "/": "/", "b": "\b",
                          "f": "\f", "n": "\n", "r": "\r", "t": "\t"}
                if e in simple:
                    buf.append(simple[e])
                elif e == "u":
                    h = s[self.i:self.i + 4]
                    if len(h) != 4 or not all(x in "0123456789abcdefABCDEF" for x in h):
                        raise Invalid("bad \\u escape")
                    self.i += 4
                    cp = int(h, 16)
                    if 0xD800 <= cp <= 0xDBFF and s.startswith("\\u", self.i):
                        h2 = s[self.i + 2:self.i + 6]
                        if len(h2) == 4 and all(x in "0123456789abcdefABCDEF" for x in h2):
                            cp2 = int(h2, 16)
                            if 0xDC00 <= cp2 <= 0xDFFF:
                                self.i += 6
                                buf.append(chr(0x10000 + ((cp - 0xD800) << 10) + (cp2 - 0xDC00)))
                                continue
                    if 0xD800 <= cp <= 0xDFFF:
                        self.has_lone_surrogate = True
                    buf.append(chr(cp))
                else:
                    raise Invalid("bad escape char")
                continue
            if ord(c) < 0x20:
                raise Invalid("control char in string")
            buf.append(c)
            self.i += 1
        return "".join(buf)

    def number(self):
        s = self.s
        st = self.i
        if self.peek() == "-":
            self.i += 1
        c = self.peek()
        if c == "0":
            self.i += 1
        elif c != "" and "1" <= c <= "9":
            while self.peek() != "" and "0" <= self.peek() <= "9":
                self.i += 1
        else:
            raise Invalid("bad number")
        if self.peek() == ".":
            self.i += 1
            if not ("0" <= self.peek() <= "9" and self.peek() != ""):
                raise Invalid("bad fraction")
            while self.peek() != "" and "0" <= self.peek() <= "9":
                self.i += 1
        if self.peek() in ("e", "E") and self.peek() != "":
            self.i += 1
            if self.peek() in ("+", "-") and self.peek() != "":
                self.i += 1
            if not ("0" <= self.peek() <= "9" and self.peek() != ""):
                raise Invalid("bad exponent")
            while self.peek() != "" and "0" <= self.peek() <= "9":
                self.i += 1
        return Num(s[st:self.i])


def parse(text):
    p = Parser(text)
    p.ws()
    v = p.value()
    p.ws()
    if p.i != len(text):
        raise Invalid("trailing data")
    return v, p.has_lone_surrogate


def is_int(v):
    return isinstance(v, Num) and v.is_int


def ascii_digits(s):
    return all("0" <= c <= "9" for c in s)


def time_min(t):
    if not isinstance(t, str) or len(t) != 5 or t[2] != ":":
        raise Invalid("bad time %r" % (t,))
    if not (ascii_digits(t[:2]) and ascii_digits(t[3:])):
        raise Invalid("bad time digits")
    h, m = int(t[:2]), int(t[3:])
    if h > 23 or m > 59:
        raise Invalid("time out of range")
    return h * 60 + m


def check_record(o):
    if not isinstance(o, dict):
        raise Invalid("not object")
    req = {"service_id", "operator", "service_date", "capacity", "stops"}
    opt = {"reserved", "cancelled", "notes"}
    keys = set(o)
    if not req <= keys:
        raise Invalid("missing %s" % sorted(req - keys))
    if keys - req - opt:
        raise Invalid("extra %s" % sorted(keys - req - opt))
    sid = o["service_id"]
    if not (isinstance(sid, str) and len(sid) == 6
            and all("A" <= c <= "Z" for c in sid[:2]) and ascii_digits(sid[2:])):
        raise Invalid("service_id")
    if o["operator"] not in ("NORTHLINE", "COASTAL", "METRO") or not isinstance(o["operator"], str):
        raise Invalid("operator")
    d = o["service_date"]
    if not (isinstance(d, str) and len(d) == 10 and d[4] == "-" and d[7] == "-"
            and ascii_digits(d[:4]) and ascii_digits(d[5:7]) and ascii_digits(d[8:])):
        raise Invalid("date format")
    try:
        dd = datetime.date(int(d[:4]), int(d[5:7]), int(d[8:]))
    except ValueError:
        raise Invalid("date not real")
    if not (datetime.date(2025, 1, 1) <= dd <= datetime.date(2030, 12, 31)):
        raise Invalid("date range")
    cap = o["capacity"]
    if not (is_int(cap) and 50 <= cap.value <= 1200):
        raise Invalid("capacity")
    if "reserved" in o:
        r = o["reserved"]
        if not (is_int(r) and 0 <= r.value <= cap.value):
            raise Invalid("reserved")
    st = o["stops"]
    if not (isinstance(st, list) and 2 <= len(st) <= 24):
        raise Invalid("stops length/type")
    codes = []
    prev_dep = None
    n = len(st)
    for i, s in enumerate(st):
        if not isinstance(s, dict) or set(s) != {"code", "arr", "dep", "platform"}:
            raise Invalid("stop %d members" % i)
        c = s["code"]
        if not (isinstance(c, str) and len(c) == 3 and all("A" <= x <= "Z" for x in c)):
            raise Invalid("stop %d code" % i)
        if c in codes:
            raise Invalid("dup code")
        codes.append(c)
        p = s["platform"]
        if not (is_int(p) and 1 <= p.value <= 12):
            raise Invalid("stop %d platform" % i)
        a, dp = s["arr"], s["dep"]
        am = None if a is None else time_min(a)
        dm = None if dp is None else time_min(dp)
        if i == 0:
            if am is not None or dm is None:
                raise Invalid("first roles")
        elif i == n - 1:
            if am is None or dm is not None:
                raise Invalid("last roles")
        else:
            if am is None or dm is None:
                raise Invalid("middle roles")
            if not (am <= dm and dm - am <= 15):
                raise Invalid("dwell")
        if i > 0:
            if not am > prev_dep:
                raise Invalid("order at %d" % i)
        prev_dep = dm
    if "cancelled" in o:
        cl = o["cancelled"]
        if not (isinstance(cl, list) and len(cl) >= 1):
            raise Invalid("cancelled type/empty")
        middle = set(codes[1:-1])
        seen = []
        for x in cl:
            if not isinstance(x, str):
                raise Invalid("cancelled non-string")
            if x in seen:
                raise Invalid("cancelled dup")
            seen.append(x)
            if x not in middle:
                raise Invalid("cancelled not middle")
    if "notes" in o:
        nt = o["notes"]
        if not (isinstance(nt, str) and len(nt) <= 200):
            raise Invalid("notes")


def verify(raw):
    """(ok, reason, lone_surrogate_flag)"""
    if len(raw) > 32768:
        return False, "size", False
    if raw[:3] == b"\xef\xbb\xbf":
        return False, "bom", False
    try:
        text = raw.decode("utf-8", "strict")
    except UnicodeDecodeError:
        return False, "utf8", False
    try:
        v, lone = parse(text)
    except Invalid as e:
        return False, "json: " + str(e), False
    except RecursionError:
        return False, "json: recursion (examiner parser limit)", False
    try:
        check_record(v)
    except Invalid as e:
        return False, str(e), lone
    return True, "ok", lone
