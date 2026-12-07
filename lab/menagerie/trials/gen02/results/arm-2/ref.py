"""Examiner's own reading of CONTRACT.md (GEN-02 v1). Strict, independent of json module."""
import datetime
import re


class Invalid(Exception):
    pass


class Num:
    __slots__ = ("text", "is_int")

    def __init__(self, text, is_int):
        self.text = text
        self.is_int = is_int

    def __repr__(self):
        return "Num(%s)" % self.text


_NUM = re.compile(r"-?(?:0|[1-9][0-9]*)(\.[0-9]+)?([eE][+-]?[0-9]+)?")
_HEX = set("0123456789abcdefABCDEF")
_ESC = {'"': '"', "\\": "\\", "/": "/", "b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t"}
_WS = " \t\n\r"


class _P:
    def __init__(self, s):
        self.s = s
        self.i = 0

    def ws(self):
        s, i = self.s, self.i
        while i < len(s) and s[i] in _WS:
            i += 1
        self.i = i

    def value(self, depth):
        if depth > 64:
            raise Invalid("too deep")
        s = self.s
        if self.i >= len(s):
            raise Invalid("eof")
        c = s[self.i]
        if c == "{":
            self.i += 1
            out = {}
            self.ws()
            if self.i < len(s) and s[self.i] == "}":
                self.i += 1
                return out
            while True:
                self.ws()
                if self.i >= len(s) or s[self.i] != '"':
                    raise Invalid("key")
                k = self.string()
                if k in out:
                    raise Invalid("dup key %r" % k)
                self.ws()
                if self.i >= len(s) or s[self.i] != ":":
                    raise Invalid("colon")
                self.i += 1
                self.ws()
                out[k] = self.value(depth + 1)
                self.ws()
                if self.i < len(s) and s[self.i] == ",":
                    self.i += 1
                    continue
                if self.i < len(s) and s[self.i] == "}":
                    self.i += 1
                    return out
                raise Invalid("obj end")
        if c == "[":
            self.i += 1
            out = []
            self.ws()
            if self.i < len(s) and s[self.i] == "]":
                self.i += 1
                return out
            while True:
                self.ws()
                out.append(self.value(depth + 1))
                self.ws()
                if self.i < len(s) and s[self.i] == ",":
                    self.i += 1
                    continue
                if self.i < len(s) and s[self.i] == "]":
                    self.i += 1
                    return out
                raise Invalid("arr end")
        if c == '"':
            return self.string()
        for lit, val in (("true", True), ("false", False), ("null", None)):
            if s.startswith(lit, self.i):
                self.i += len(lit)
                return val
        m = _NUM.match(s, self.i)
        if m and m.end() > self.i:
            self.i = m.end()
            return Num(m.group(0), m.group(1) is None and m.group(2) is None)
        raise Invalid("bad token at %d" % self.i)

    def string(self):
        s = self.s
        assert s[self.i] == '"'
        self.i += 1
        out = []
        while True:
            if self.i >= len(s):
                raise Invalid("unterminated")
            c = s[self.i]
            if c == '"':
                self.i += 1
                break
            if ord(c) < 0x20:
                raise Invalid("ctrl in string")
            if c == "\\":
                if self.i + 1 >= len(s):
                    raise Invalid("esc eof")
                e = s[self.i + 1]
                if e in _ESC:
                    out.append(_ESC[e])
                    self.i += 2
                elif e == "u":
                    h = s[self.i + 2:self.i + 6]
                    if len(h) != 4 or any(ch not in _HEX for ch in h):
                        raise Invalid("bad \\u")
                    out.append(chr(int(h, 16)))
                    self.i += 6
                else:
                    raise Invalid("bad escape")
            else:
                out.append(c)
                self.i += 1
        # combine surrogate pairs
        res = []
        j = 0
        while j < len(out):
            a = out[j]
            if len(a) == 1 and 0xD800 <= ord(a) <= 0xDBFF and j + 1 < len(out) and len(out[j + 1]) == 1 \
                    and 0xDC00 <= ord(out[j + 1]) <= 0xDFFF:
                res.append(chr(0x10000 + ((ord(a) - 0xD800) << 10) + (ord(out[j + 1]) - 0xDC00)))
                j += 2
            else:
                res.append(a)
                j += 1
        return "".join(res)


def parse(text):
    p = _P(text)
    p.ws()
    v = p.value(0)
    p.ws()
    if p.i != len(text):
        raise Invalid("trailing data")
    return v


def _isint(v):
    return isinstance(v, Num) and v.is_int


def _ival(v):
    t = v.text
    neg = t.startswith("-")
    d = t.lstrip("-")
    if len(d) > 9:
        return -10 ** 9 if neg else 10 ** 9
    return int(t)


def _date(s, lo_year=1):
    if not isinstance(s, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", s):
        raise Invalid("date form %r" % (s,))
    try:
        return datetime.date(int(s[0:4]), int(s[5:7]), int(s[8:10]))
    except ValueError:
        raise Invalid("not a real date %r" % s)


def check(raw):
    if len(raw) > 32768:
        raise Invalid("too long")
    if raw[:3] == b"\xef\xbb\xbf":
        raise Invalid("bom")
    try:
        text = raw.decode("utf-8", "strict")
    except UnicodeDecodeError:
        raise Invalid("utf8")
    r = parse(text)
    if not isinstance(r, dict):
        raise Invalid("not object")
    req = {"sample_id", "site", "collected_on", "temperature_c", "volume_ul", "aliquots", "custody"}
    opt = {"freezer_id", "comment"}
    ks = set(r)
    if not req <= ks:
        raise Invalid("missing %s" % (req - ks))
    if ks - req - opt:
        raise Invalid("extra %s" % (ks - req - opt))
    sid = r["sample_id"]
    if not isinstance(sid, str) or not re.fullmatch(r"S-[A-Z]{2}-[0-9]{5}", sid):
        raise Invalid("sample_id")
    if not isinstance(r["site"], str) or r["site"] not in ("NORTH", "SOUTH", "EAST", "WEST"):
        raise Invalid("site")
    co = _date(r["collected_on"])
    if not (datetime.date(2021, 1, 1) <= co <= datetime.date(2029, 12, 31)):
        raise Invalid("collected_on range")
    t = r["temperature_c"]
    if not isinstance(t, str) or not re.fullmatch(r"-?[0-9]{1,2}\.[0-9]", t):
        raise Invalid("temp form")
    neg = t.startswith("-")
    body = t[1:] if neg else t
    ip, fp = body.split(".")
    tenths = int(ip) * 10 + int(fp)
    if neg:
        tenths = -tenths
    if not (-800 <= tenths <= 250):
        raise Invalid("temp range")
    vol = r["volume_ul"]
    if not _isint(vol) or not (1 <= _ival(vol) <= 5000):
        raise Invalid("volume_ul")
    vol = _ival(vol)
    al = r["aliquots"]
    if not isinstance(al, list) or not (1 <= len(al) <= 20):
        raise Invalid("aliquots")
    ids = set()
    total = 0
    anyfrozen = False
    for a in al:
        if not isinstance(a, dict) or set(a) != {"id", "ul", "frozen"}:
            raise Invalid("aliquot shape")
        if not isinstance(a["id"], str) or not re.fullmatch(r"A[0-9]{2}", a["id"]):
            raise Invalid("aliquot id")
        if a["id"] in ids:
            raise Invalid("dup aliquot id")
        ids.add(a["id"])
        if not _isint(a["ul"]) or not (1 <= _ival(a["ul"]) <= 500):
            raise Invalid("ul")
        total += _ival(a["ul"])
        if type(a["frozen"]) is not bool:
            raise Invalid("frozen")
        anyfrozen = anyfrozen or a["frozen"]
    if total > vol:
        raise Invalid("sum > volume")
    cu = r["custody"]
    if not isinstance(cu, list) or not (1 <= len(cu) <= 10):
        raise Invalid("custody")
    prev = None
    for k, c in enumerate(cu):
        if not isinstance(c, dict) or set(c) != {"by", "at"}:
            raise Invalid("custody shape")
        if not isinstance(c["by"], str) or not (1 <= len(c["by"]) <= 40):
            raise Invalid("by")
        at = c["at"]
        if not isinstance(at, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}", at):
            raise Invalid("at form")
        try:
            dt = datetime.datetime(int(at[0:4]), int(at[5:7]), int(at[8:10]), int(at[11:13]), int(at[14:16]))
        except ValueError:
            raise Invalid("at real")
        if prev is not None and not (dt > prev):
            raise Invalid("at order")
        if k == 0 and dt.date() < co:
            raise Invalid("first at before collected_on")
        prev = dt
    if anyfrozen != ("freezer_id" in r):
        raise Invalid("freezer_id presence")
    if "freezer_id" in r:
        f = r["freezer_id"]
        if not isinstance(f, str) or not re.fullmatch(r"F[0-9]{3}", f):
            raise Invalid("freezer_id form")
    if anyfrozen and tenths > -200:
        raise Invalid("frozen but warm")
    if "comment" in r:
        if not isinstance(r["comment"], str) or len(r["comment"]) > 300:
            raise Invalid("comment")
    return True


def verdict(raw):
    try:
        check(raw)
        return "ACCEPT", "ok"
    except Invalid as e:
        return "REJECT", str(e)
