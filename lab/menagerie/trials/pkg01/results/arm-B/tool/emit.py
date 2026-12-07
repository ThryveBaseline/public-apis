"""Generic JSON text builder for probes (standard library only).

A document is built from: None, True, False, int, str, list, Obj (ordered
members, names may repeat, a name may be a Raw), and Raw (JSON text inserted
verbatim, which may be deliberately invalid).
"""
import copy

DELETE = object()


class Raw:
    __slots__ = ("text",)

    def __init__(self, text):
        self.text = text

    def __eq__(self, other):
        return isinstance(other, Raw) and other.text == self.text

    def __hash__(self):
        return hash(("Raw", self.text))

    def __repr__(self):
        return "Raw(%r)" % self.text


class Obj:
    __slots__ = ("pairs",)

    def __init__(self, pairs=()):
        self.pairs = [[k, v] for k, v in pairs]

    def keys(self):
        return [k for k, _ in self.pairs]

    def index(self, key):
        for i, (k, _) in enumerate(self.pairs):
            if k == key:
                return i
        raise KeyError(key)

    def __contains__(self, key):
        return any(k == key for k, _ in self.pairs)

    def __getitem__(self, key):
        return self.pairs[self.index(key)][1]

    def __setitem__(self, key, value):
        try:
            self.pairs[self.index(key)][1] = value
        except KeyError:
            self.pairs.append([key, value])

    def __delitem__(self, key):
        del self.pairs[self.index(key)]

    def add(self, key, value, pos=None):
        """Add a member even if the name already exists."""
        if pos is None:
            self.pairs.append([key, value])
        else:
            self.pairs.insert(pos, [key, value])

    def rename(self, key, new_key):
        self.pairs[self.index(key)][0] = new_key


def from_py(x):
    if isinstance(x, dict):
        return Obj((k, from_py(v)) for k, v in x.items())
    if isinstance(x, list):
        return [from_py(v) for v in x]
    return x


def get_in(root, path):
    cur = root
    for p in path:
        cur = cur[p]
    return cur


def set_in(root, path, value):
    """Deep copy of root with the member/element at path replaced (or
    removed when value is DELETE)."""
    new = copy.deepcopy(root)
    parent = get_in(new, path[:-1])
    if value is DELETE:
        del parent[path[-1]]
    else:
        parent[path[-1]] = copy.deepcopy(value)
    return new


def edit(root, fn):
    """Deep copy of root, passed to fn for in-place edits."""
    new = copy.deepcopy(root)
    fn(new)
    return new


_SHORT = {8: "\\b", 9: "\\t", 10: "\\n", 12: "\\f", 13: "\\r"}


def jstr(s):
    """Minimal JSON string: escape quote, backslash, controls; rest raw."""
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif o < 0x20:
            out.append(_SHORT.get(o, "\\u%04x" % o))
        else:
            out.append(ch)
    return '"' + "".join(out) + '"'


def uesc(s, pick=None, upper=False):
    """JSON string text with the picked characters written as \\u escapes
    (surrogate pairs for non-BMP). pick(i, ch) -> bool; None picks all."""
    fmt = "\\u%04X" if upper else "\\u%04x"
    out = []
    for i, ch in enumerate(s):
        if pick is None or pick(i, ch):
            o = ord(ch)
            if o > 0xFFFF:
                o -= 0x10000
                out.append(fmt % (0xD800 + (o >> 10)) + fmt % (0xDC00 + (o & 0x3FF)))
            else:
                out.append(fmt % o)
        else:
            out.append(jstr(ch)[1:-1])
    return '"' + "".join(out) + '"'


def first_char(i, ch):
    return i == 0


def dumps(v, indent=2, enc=None, kenc=None, reverse=False):
    """Serialize. indent=None gives compact output. enc/kenc encode string
    values/names. reverse=True writes every object's members in reverse."""
    enc = enc or jstr
    kenc = kenc or jstr
    colon = ":" if indent is None else ": "

    def wrap(o, c, items, lvl):
        if not items:
            return o + c
        if indent is None:
            return o + ",".join(items) + c
        pad = "\n" + " " * (indent * (lvl + 1))
        return o + pad + ("," + pad).join(items) + "\n" + " " * (indent * lvl) + c

    def go(x, lvl):
        if isinstance(x, Raw):
            return x.text
        if x is None:
            return "null"
        if x is True:
            return "true"
        if x is False:
            return "false"
        if isinstance(x, int):
            return str(x)
        if isinstance(x, str):
            return enc(x)
        if isinstance(x, list):
            return wrap("[", "]", [go(e, lvl + 1) for e in x], lvl)
        if isinstance(x, Obj):
            pairs = x.pairs[::-1] if reverse else x.pairs
            items = [(k.text if isinstance(k, Raw) else kenc(k)) + colon + go(val, lvl + 1)
                     for k, val in pairs]
            return wrap("{", "}", items, lvl)
        raise TypeError("cannot emit %r" % (x,))

    return go(v, 0)


def render(v, **kw):
    return dumps(v, **kw).encode("utf-8")


def pad_ws(raw, size, lead=b""):
    """Pad raw with JSON whitespace (lead in front, spaces/LF behind) to
    exactly size bytes."""
    need = size - len(raw) - len(lead)
    if need < 0:
        raise ValueError("record already longer than %d bytes" % size)
    tail = (b" " * 63 + b"\n") * (need // 64 + 1)
    return lead + raw + tail[:need]
