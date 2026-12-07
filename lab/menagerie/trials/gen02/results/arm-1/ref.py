"""My own reading of CONTRACT.md, used to compute expected verdicts."""
import datetime
import re
from decimal import Decimal


class Num:
    def __init__(self, text):
        self.text = text
        self.is_int = not any(c in text for c in ".eE")


class Bad(Exception):
    pass


WS = " \t\n\r"
MAXDEPTH = 64


class Parser:
    def __init__(self, s):
        self.s = s
        self.i = 0
        self.lone_surrogate = False

    def ws(self):
        while self.i < len(self.s) and self.s[self.i] in WS:
            self.i += 1

    def value(self, depth):
        if depth > MAXDEPTH:
            raise Bad("too deep")
        s = self.s
        if self.i >= len(s):
            raise Bad("eof")
        c = s[self.i]
        if c == "{":
            self.i += 1
            pairs = []
            self.ws()
            if self.i < len(s) and s[self.i] == "}":
                self.i += 1
                return ("obj", pairs)
            while True:
                self.ws()
                if self.i >= len(s) or s[self.i] != '"':
                    raise Bad("key")
                k = self.string()
                self.ws()
                if self.i >= len(s) or s[self.i] != ":":
                    raise Bad("colon")
                self.i += 1
                self.ws()
                v = self.value(depth + 1)
                pairs.append((k, v))
                self.ws()
                if self.i < len(s) and s[self.i] == ",":
                    self.i += 1
                    continue
                if self.i < len(s) and s[self.i] == "}":
                    self.i += 1
                    return ("obj", pairs)
                raise Bad("obj end")
        if c == "[":
            self.i += 1
            items = []
            self.ws()
            if self.i < len(s) and s[self.i] == "]":
                self.i += 1
                return ("arr", items)
            while True:
                self.ws()
                items.append(self.value(depth + 1))
                self.ws()
                if self.i < len(s) and s[self.i] == ",":
                    self.i += 1
                    continue
                if self.i < len(s) and s[self.i] == "]":
                    self.i += 1
                    return ("arr", items)
                raise Bad("arr end")
        if c == '"':
            return ("str", self.string())
        for lit, val in (("true", True), ("false", False), ("null", None)):
            if s.startswith(lit, self.i):
                self.i += len(lit)
                return ("lit", val)
        m = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][-+]?[0-9]+)?").match(s, self.i)
        if m and m.end() > self.i:
            self.i = m.end()
            return ("num", Num(m.group()))
        raise Bad("bad value at %d" % self.i)

    def string(self):
        s = self.s
        assert s[self.i] == '"'
        self.i += 1
        out = []
        while True:
            if self.i >= len(s):
                raise Bad("unterminated")
            c = s[self.i]
            if c == '"':
                self.i += 1
                break
            if ord(c) < 0x20:
                raise Bad("control char")
            if c == "\\":
                self.i += 1
                if self.i >= len(s):
                    raise Bad("eof esc")
                e = s[self.i]
                simple = {'"': '"', "\\": "\\", "/": "/", "b": "\b", "f": "\f",
                          "n": "\n", "r": "\r", "t": "\t"}
                if e in simple:
                    out.append(simple[e])
                    self.i += 1
                elif e == "u":
                    h = s[self.i + 1:self.i + 5]
                    if len(h) != 4 or not all(x in "0123456789abcdefABCDEF" for x in h):
                        raise Bad("bad \\u")
                    out.append(int(h, 16))
                    self.i += 5
                else:
                    raise Bad("bad escape")
                continue
            out.append(c)
            self.i += 1
        # combine surrogate pairs among int code units
        res = []
        j = 0
        while j < len(out):
            x = out[j]
            if isinstance(x, int):
                if 0xD800 <= x <= 0xDBFF and j + 1 < len(out) and isinstance(out[j + 1], int) \
                        and 0xDC00 <= out[j + 1] <= 0xDFFF:
                    res.append(chr(0x10000 + ((x - 0xD800) << 10) + (out[j + 1] - 0xDC00)))
                    j += 2
                    continue
                if 0xD800 <= x <= 0xDFFF:
                    self.lone_surrogate = True
                res.append(chr(x))
            else:
                res.append(x)
            j += 1
        return "".join(res)


def parse(text):
    p = Parser(text)
    p.ws()
    v = p.value(0)
    p.ws()
    if p.i != len(text):
        raise Bad("extra data")
    return v, p.lone_surrogate


def as_dict(node, path):
    if node[0] != "obj":
        raise Bad(path + " not object")
    d = {}
    for k, v in node[1]:
        if k in d:
            raise Bad("duplicate key " + repr(k))
        d[k] = v
    return d


def check_dups(node):
    if node[0] == "obj":
        as_dict(node, "")
        for _, v in node[1]:
            check_dups(v)
    elif node[0] == "arr":
        for v in node[1]:
            check_dups(v)


def get_str(node, name):
    if node[0] != "str":
        raise Bad(name + " not string")
    return node[1]


def get_int(node, name):
    if node[0] != "num" or not node[1].is_int:
        raise Bad(name + " not integer")
    return int(node[1].text) if len(node[1].text) < 50 else (10 ** 60 if node[1].text[0] != "-" else -10 ** 60)


def real_date(y, m, d):
    try:
        return datetime.date(y, m, d)
    except ValueError:
        return None


def verify(raw):
    try:
        return _verify(raw)
    except Bad as e:
        return False, str(e)


def _verify(raw):
    if len(raw) > 32768:
        raise Bad("too long")
    if raw[:3] == b"\xef\xbb\xbf":
        raise Bad("bom")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise Bad("utf8")
    root, lone = parse(text)
    check_dups(root)
    rec = as_dict(root, "root")
    req = {"sample_id", "site", "collected_on", "temperature_c", "volume_ul", "aliquots", "custody"}
    opt = {"freezer_id", "comment"}
    keys = set(rec)
    if not req <= keys:
        raise Bad("missing " + str(sorted(req - keys)))
    if not keys <= req | opt:
        raise Bad("extra " + str(sorted(keys - req - opt)))
    sid = get_str(rec["sample_id"], "sample_id")
    if not re.fullmatch(r"S-[A-Z]{2}-[0-9]{5}", sid):
        raise Bad("sample_id")
    site = get_str(rec["site"], "site")
    if site not in ("NORTH", "SOUTH", "EAST", "WEST"):
        raise Bad("site")
    co = get_str(rec["collected_on"], "collected_on")
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", co):
        raise Bad("collected_on form")
    cod = real_date(int(co[:4]), int(co[5:7]), int(co[8:]))
    if cod is None or not (datetime.date(2021, 1, 1) <= cod <= datetime.date(2029, 12, 31)):
        raise Bad("collected_on date")
    t = get_str(rec["temperature_c"], "temperature_c")
    if not re.fullmatch(r"-?[0-9]{1,2}\.[0-9]", t):
        raise Bad("temperature form")
    tv = Decimal(t)
    if not (Decimal("-80.0") <= tv <= Decimal("25.0")):
        raise Bad("temperature range")
    vol = get_int(rec["volume_ul"], "volume_ul")
    if not 1 <= vol <= 5000:
        raise Bad("volume range")
    al = rec["aliquots"]
    if al[0] != "arr" or not 1 <= len(al[1]) <= 20:
        raise Bad("aliquots")
    ids = set()
    total = 0
    any_frozen = False
    for a in al[1]:
        ad = as_dict(a, "aliquot")
        if set(ad) != {"id", "ul", "frozen"}:
            raise Bad("aliquot keys")
        i = get_str(ad["id"], "id")
        if not re.fullmatch(r"A[0-9]{2}", i):
            raise Bad("aliquot id")
        if i in ids:
            raise Bad("dup id")
        ids.add(i)
        ul = get_int(ad["ul"], "ul")
        if not 1 <= ul <= 500:
            raise Bad("ul range")
        total += ul
        fr = ad["frozen"]
        if fr[0] != "lit" or fr[1] not in (True, False) or fr[1] is None:
            raise Bad("frozen")
        if fr[1] is True:
            any_frozen = True
    if total > vol:
        raise Bad("sum")
    cu = rec["custody"]
    if cu[0] != "arr" or not 1 <= len(cu[1]) <= 10:
        raise Bad("custody")
    prev = None
    for n, c in enumerate(cu[1]):
        cd = as_dict(c, "custody")
        if set(cd) != {"by", "at"}:
            raise Bad("custody keys")
        by = get_str(cd["by"], "by")
        if not 1 <= len(by) <= 40:
            raise Bad("by len")
        at = get_str(cd["at"], "at")
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}", at):
            raise Bad("at form")
        y = int(at[:4])
        if y < 1:
            raise Bad("at year")
        d = real_date(y, int(at[5:7]), int(at[8:10]))
        if d is None:
            raise Bad("at date")
        if not (int(at[11:13]) <= 23 and int(at[14:16]) <= 59):
            raise Bad("at time")
        if prev is not None and not at > prev:
            raise Bad("not increasing")
        if n == 0 and d < cod:
            raise Bad("first before collected_on")
        prev = at
    if "freezer_id" in rec:
        f = get_str(rec["freezer_id"], "freezer_id")
        if not re.fullmatch(r"F[0-9]{3}", f):
            raise Bad("freezer_id form")
    if ("freezer_id" in rec) != any_frozen:
        raise Bad("freezer iff frozen")
    if any_frozen and tv > Decimal("-20.0"):
        raise Bad("frozen temp")
    if "comment" in rec:
        cm = get_str(rec["comment"], "comment")
        if len(cm) > 300:
            raise Bad("comment len")
    return True, "ok" + (" (lone surrogate)" if lone else "")
