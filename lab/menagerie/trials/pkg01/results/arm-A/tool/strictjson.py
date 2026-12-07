"""Strict RFC 8259 JSON parser (generic, standard library only).

Differences from the standard ``json`` module, all deliberate:
  * only RFC 8259 syntax: no NaN/Infinity, no leading zeros, ASCII digits only;
  * a duplicate member name in any object (after escape decoding) is an error;
  * numbers come back as ``Number`` objects that keep their source text, so a
    caller can tell ``100`` from ``100.0`` and ``1e2``;
  * iterative, so arbitrarily deep nesting cannot overflow the Python stack;
  * no limit on integer digits.
Escaped surrogate pairs are combined; a lone escaped surrogate is kept as a
single code point.
"""
import re


class JSONError(ValueError):
    pass


class Number:
    """A JSON number token. ``json_number`` lets other modules recognise it
    without importing this module."""

    json_number = True
    __slots__ = ("text",)

    def __init__(self, text):
        self.text = text

    @property
    def is_integer_syntax(self):
        t = self.text
        return "." not in t and "e" not in t and "E" not in t

    def int_value(self):
        """Exact value of an integer-syntax token (no int() digit limit)."""
        t = self.text
        neg = t.startswith("-")
        digits = t[1:] if neg else t
        v = 0
        for k in range(0, len(digits), 1000):
            chunk = digits[k:k + 1000]
            v = v * 10 ** len(chunk) + int(chunk)
        return -v if neg else v

    def __repr__(self):
        return "Number(%r)" % self.text


_NUM = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")
_PLAIN = re.compile(r'[^"\\\x00-\x1f]*')
_HEX = frozenset("0123456789abcdefABCDEF")
_ESC = {'"': '"', "\\": "\\", "/": "/", "b": "\b", "f": "\f",
        "n": "\n", "r": "\r", "t": "\t"}
_WS = frozenset(" \t\n\r")


def _ws(s, i):
    n = len(s)
    while i < n and s[i] in _WS:
        i += 1
    return i


def _hex4(s, i):
    h = s[i:i + 4]
    if len(h) != 4 or any(c not in _HEX for c in h):
        raise JSONError("bad \\u escape at %d" % i)
    return int(h, 16)


def _string(s, i):
    """Parse a string starting at s[i] == '"'. Returns (value, next index)."""
    i += 1
    n = len(s)
    out = []
    while True:
        m = _PLAIN.match(s, i)
        if m.end() > i:
            out.append(m.group())
            i = m.end()
        if i >= n:
            raise JSONError("unterminated string")
        c = s[i]
        if c == '"':
            return "".join(out), i + 1
        if c == "\\":
            if i + 1 >= n:
                raise JSONError("unterminated escape")
            e = s[i + 1]
            if e in _ESC:
                out.append(_ESC[e])
                i += 2
                continue
            if e == "u":
                cp = _hex4(s, i + 2)
                i += 6
                if 0xD800 <= cp <= 0xDBFF and s.startswith("\\u", i):
                    lo = _hex4(s, i + 2)
                    if 0xDC00 <= lo <= 0xDFFF:
                        cp = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00)
                        i += 6
                out.append(chr(cp))
                continue
            raise JSONError("bad escape at %d" % i)
        raise JSONError("control character in string at %d" % i)


def _key(s, i):
    if i >= len(s) or s[i] != '"':
        raise JSONError("expected member name at %d" % i)
    k, i = _string(s, i)
    i = _ws(s, i)
    if i >= len(s) or s[i] != ":":
        raise JSONError("expected ':' at %d" % i)
    return k, _ws(s, i + 1)


def loads(s):
    """Parse text ``s`` (a str) holding exactly one JSON value with optional
    surrounding JSON whitespace. Raises JSONError on any deviation."""
    n = len(s)
    i = _ws(s, 0)
    stack = []  # frames: [container, pending member name]
    while True:
        if i >= n:
            raise JSONError("unexpected end of input")
        c = s[i]
        if c == "{":
            i = _ws(s, i + 1)
            if i < n and s[i] == "}":
                val, i = {}, i + 1
            else:
                k, i = _key(s, i)
                stack.append([{}, k])
                continue
        elif c == "[":
            i = _ws(s, i + 1)
            if i < n and s[i] == "]":
                val, i = [], i + 1
            else:
                stack.append([[], None])
                continue
        elif c == '"':
            val, i = _string(s, i)
        elif s.startswith("true", i):
            val, i = True, i + 4
        elif s.startswith("false", i):
            val, i = False, i + 5
        elif s.startswith("null", i):
            val, i = None, i + 4
        else:
            m = _NUM.match(s, i)
            if not m:
                raise JSONError("unexpected character at %d" % i)
            val, i = Number(m.group()), m.end()
        # attach the finished value to its container(s)
        while True:
            i = _ws(s, i)
            if not stack:
                if i != n:
                    raise JSONError("trailing data at %d" % i)
                return val
            frame = stack[-1]
            cont = frame[0]
            if isinstance(cont, dict):
                if frame[1] in cont:
                    raise JSONError("duplicate member name %r" % frame[1])
                cont[frame[1]] = val
                if i < n and s[i] == ",":
                    frame[1], i = _key(s, _ws(s, i + 1))
                    break
                if i < n and s[i] == "}":
                    stack.pop()
                    val, i = cont, i + 1
                    continue
                raise JSONError("expected ',' or '}' at %d" % i)
            cont.append(val)
            if i < n and s[i] == ",":
                i = _ws(s, i + 1)
                break
            if i < n and s[i] == "]":
                stack.pop()
                val, i = cont, i + 1
                continue
            raise JSONError("expected ',' or ']' at %d" % i)
