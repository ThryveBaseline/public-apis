"""Strict RFC 8259 JSON parser (generic; standard library only).

Differences from the stdlib json module, all deliberate:
  * NaN / Infinity / -Infinity are syntax errors.
  * Duplicate member names (compared after escape decoding) are errors.
  * Numbers are kept as their exact source text (Num), so a checker can tell
    100 from 100.0 / 1e2 and never converts a huge literal to int.
  * Only ASCII digits are digits; only space, tab, LF, CR are whitespace.
  * Nesting deeper than max_depth is an error (no recursion blow-up).
"""
import re


class JSONError(ValueError):
    pass


class Num:
    """A JSON number, kept as source text."""
    __slots__ = ("text",)

    def __init__(self, text):
        self.text = text

    @property
    def is_int(self):
        t = self.text
        return "." not in t and "e" not in t and "E" not in t

    def int_value(self, clamp=10 ** 15):
        """Value of an integer literal; literals with more than 15 digits are
        clamped to +-(clamp + 1) instead of being converted."""
        t = self.text
        neg = t.startswith("-")
        digits = t[1:] if neg else t
        v = clamp + 1 if len(digits) > 15 else int(digits)
        return -v if neg else v

    def __repr__(self):
        return "Num(%s)" % self.text


class Obj:
    """A JSON object: ordered pairs plus a name -> value map (names unique)."""
    __slots__ = ("pairs", "map")

    def __init__(self, pairs, mapping):
        self.pairs = pairs
        self.map = mapping

    def __repr__(self):
        return "Obj(%r)" % (self.pairs,)


_WS = re.compile(r"[ \t\n\r]*")
_NUM = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")
_PLAIN = re.compile(r'[^"\\\x00-\x1f]+')
_HEX = frozenset("0123456789abcdefABCDEF")
_SIMPLE = {'"': '"', "\\": "\\", "/": "/", "b": "\b", "f": "\f",
           "n": "\n", "r": "\r", "t": "\t"}


def loads(text, max_depth=64):
    """Parse exactly one JSON value surrounded by optional JSON whitespace."""
    p = _Parser(text, max_depth)
    i = _WS.match(text, 0).end()
    value, i = p.value(i, 1)
    i = _WS.match(text, i).end()
    if i != len(text):
        raise JSONError("extra data at offset %d" % i)
    return value


class _Parser:
    def __init__(self, s, max_depth):
        self.s = s
        self.n = len(s)
        self.max_depth = max_depth

    def ws(self, i):
        return _WS.match(self.s, i).end()

    def value(self, i, depth):
        s = self.s
        if i >= self.n:
            raise JSONError("unexpected end of input")
        c = s[i]
        if c == "{":
            return self.obj(i, depth)
        if c == "[":
            return self.arr(i, depth)
        if c == '"':
            return self.string(i)
        if c == "t" and s.startswith("true", i):
            return True, i + 4
        if c == "f" and s.startswith("false", i):
            return False, i + 5
        if c == "n" and s.startswith("null", i):
            return None, i + 4
        m = _NUM.match(s, i)
        if m:
            return Num(m.group()), m.end()
        raise JSONError("unexpected character %r at offset %d" % (c, i))

    def obj(self, i, depth):
        if depth > self.max_depth:
            raise JSONError("nesting deeper than %d" % self.max_depth)
        s, n = self.s, self.n
        i = self.ws(i + 1)
        pairs, mapping = [], {}
        if i < n and s[i] == "}":
            return Obj(pairs, mapping), i + 1
        while True:
            if i >= n or s[i] != '"':
                raise JSONError("expected member name at offset %d" % i)
            key, i = self.string(i)
            i = self.ws(i)
            if i >= n or s[i] != ":":
                raise JSONError("expected ':' at offset %d" % i)
            val, i = self.value(self.ws(i + 1), depth + 1)
            if key in mapping:
                raise JSONError("duplicate member name %r" % key)
            mapping[key] = val
            pairs.append((key, val))
            i = self.ws(i)
            if i >= n:
                raise JSONError("unterminated object")
            if s[i] == ",":
                i = self.ws(i + 1)
                continue
            if s[i] == "}":
                return Obj(pairs, mapping), i + 1
            raise JSONError("expected ',' or '}' at offset %d" % i)

    def arr(self, i, depth):
        if depth > self.max_depth:
            raise JSONError("nesting deeper than %d" % self.max_depth)
        s, n = self.s, self.n
        i = self.ws(i + 1)
        items = []
        if i < n and s[i] == "]":
            return items, i + 1
        while True:
            val, i = self.value(i, depth + 1)
            items.append(val)
            i = self.ws(i)
            if i >= n:
                raise JSONError("unterminated array")
            if s[i] == ",":
                i = self.ws(i + 1)
                continue
            if s[i] == "]":
                return items, i + 1
            raise JSONError("expected ',' or ']' at offset %d" % i)

    def hex4(self, j):
        h = self.s[j:j + 4]
        if len(h) != 4 or any(ch not in _HEX for ch in h):
            raise JSONError("bad \\u escape at offset %d" % j)
        return int(h, 16)

    def string(self, i):
        s, n = self.s, self.n
        i += 1
        buf = []
        while True:
            m = _PLAIN.match(s, i)
            if m:
                buf.append(m.group())
                i = m.end()
            if i >= n:
                raise JSONError("unterminated string")
            c = s[i]
            if c == '"':
                return "".join(buf), i + 1
            if c == "\\":
                if i + 1 >= n:
                    raise JSONError("unterminated escape")
                e = s[i + 1]
                if e in _SIMPLE:
                    buf.append(_SIMPLE[e])
                    i += 2
                    continue
                if e == "u":
                    cp = self.hex4(i + 2)
                    i += 6
                    if 0xD800 <= cp <= 0xDBFF and s.startswith("\\u", i):
                        lo = self.hex4(i + 2)
                        if 0xDC00 <= lo <= 0xDFFF:
                            cp = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00)
                            i += 6
                    buf.append(chr(cp))
                    continue
                raise JSONError("bad escape \\%s at offset %d" % (e, i))
            raise JSONError("raw control character U+%04X in string" % ord(c))
