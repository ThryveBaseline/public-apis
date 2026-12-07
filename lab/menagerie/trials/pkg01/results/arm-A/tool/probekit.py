"""Generic probe-building kit for JSON-record contracts (standard library only).

Nothing in here knows the rail contract. It offers:
  * Raw / Obj: verbatim JSON fragments and objects with duplicate or escaped
    member names;
  * render(): deterministic serialisation in several whitespace/escape styles;
  * path helpers, byte-level injection and size padding;
  * ProbeSet: collects probes, labels them with the oracle, de-duplicates,
    checks hand-written intent against the oracle, trims to a budget by
    priority and writes probes.jsonl;
  * pairwise(): deterministic greedy strength-2 covering array;
  * spread(): rows that walk every level of every factor next to a fixed
    violation (used for "extreme + violation" pairs);
  * json_syntax_family(): contract-independent byte/JSON-layer probes.
"""
import base64
import copy
import json


class Raw:
    """A verbatim JSON text fragment (value, or member name when used as a key)."""
    __slots__ = ("text",)

    def __init__(self, text):
        self.text = text


class Obj:
    """An object given as an ordered list of (name, value); names may repeat."""
    __slots__ = ("items",)

    def __init__(self, items):
        self.items = list(items)


STYLES = {
    # name: (indent, newline, key separator, escape-all, reverse members, trailer)
    "pretty": ("  ", "\n", ": ", False, False, "\n"),
    "compact": (None, "", ":", False, False, ""),
    "crlf_rev": ("\t", "\r\n", " : ", False, True, "\r\n"),
    "uescape": ("  ", "\n", ": ", True, False, "\n"),
}


def _esc_all(s):
    out = []
    for ch in s:
        cp = ord(ch)
        if cp > 0xFFFF:
            v = cp - 0x10000
            out.append("\\u%04x\\u%04x" % (0xD800 + (v >> 10), 0xDC00 + (v & 0x3FF)))
        else:
            out.append("\\u%04x" % cp)
    return '"' + "".join(out) + '"'


def render(value, style="pretty"):
    indent, nl, ksep, esc_all, rev, trailer = STYLES[style]

    def s(x):
        if isinstance(x, Raw):
            return x.text
        return _esc_all(x) if esc_all else json.dumps(x, ensure_ascii=False)

    def r(v, lvl):
        if isinstance(v, Raw):
            return v.text
        if v is None:
            return "null"
        if v is True:
            return "true"
        if v is False:
            return "false"
        if isinstance(v, int):
            return str(v)
        if isinstance(v, str):
            return s(v)
        if isinstance(v, (dict, Obj)):
            items = list(v.items()) if isinstance(v, dict) else list(v.items)
            if rev:
                items.reverse()
            parts = [s(k) + ksep + r(x, lvl + 1) for k, x in items]
            open_, close = "{", "}"
        elif isinstance(v, (list, tuple)):
            parts = [r(x, lvl + 1) for x in v]
            open_, close = "[", "]"
        else:
            raise TypeError("cannot render %r" % (v,))
        if not parts:
            return open_ + close
        if indent is None:
            return open_ + ",".join(parts) + close
        pad = nl + indent * (lvl + 1)
        return open_ + pad + ("," + pad).join(parts) + nl + indent * lvl + close

    return r(value, 0) + trailer


def encode(value, style="pretty"):
    return render(value, style).encode("utf-8")


# ---------------------------------------------------------------- paths

def getp(rec, path):
    for k in path:
        rec = rec[k]
    return rec


def setp(rec, path, value):
    getp(rec, path[:-1])[path[-1]] = value
    return rec


def delp(rec, path):
    del getp(rec, path[:-1])[path[-1]]
    return rec


def mutated(rec, path, value):
    r = copy.deepcopy(rec)
    return setp(r, path, value)


def without(rec, path):
    r = copy.deepcopy(rec)
    return delp(r, path)


def as_obj(d):
    """Shallow dict -> Obj so members can be duplicated or renamed."""
    return Obj(list(d.items()))


_MARK = "\u2063MARK\u2063"


def inject(rec, path, payload, style="pretty", prefix="ab", suffix="cd"):
    """Render rec with the string at path set to prefix+payload+suffix, where
    payload is raw bytes spliced in after encoding (may be invalid UTF-8)."""
    r = mutated(rec, path, prefix + _MARK + suffix)
    data = encode(r, style)
    return data.replace(_MARK.encode("utf-8"), payload)


def pad(data, total, where="end"):
    """Pad JSON bytes with spaces to exactly `total` bytes. where: start/end/inner
    (inner = right after the first '{' or '[')."""
    need = total - len(data)
    if need < 0:
        raise ValueError("record already longer than %d" % total)
    if where == "start":
        return b" " * need + data
    if where == "end":
        return data + b" " * need
    k = min(i for i in (data.find(b"{"), data.find(b"[")) if i >= 0) + 1
    return data[:k] + b" " * need + data[k:]


# ---------------------------------------------------------------- probe set

class ProbeSet:
    def __init__(self, verify, limit=250):
        self.verify = verify
        self.limit = limit
        self.items = []
        self._by_bytes = {}
        self._ids = set()
        self.mismatches = []   # (id, intent, oracle)
        self.duplicates = []   # (dropped id, kept id)

    def add(self, pid, data, why, layer, intent=None, prio=2, style="pretty"):
        raw = bytes(data) if isinstance(data, (bytes, bytearray)) else encode(data, style)
        if raw in self._by_bytes:
            self.duplicates.append((pid, self._by_bytes[raw]))
            return
        base, k = pid, 2
        while pid in self._ids:
            pid = "%s~%d" % (base, k)
            k += 1
        ok = bool(self.verify(raw))
        if intent is not None and (intent == "A") != ok:
            self.mismatches.append((pid, intent, "A" if ok else "R"))
        self._ids.add(pid)
        self._by_bytes[raw] = pid
        self.items.append({"id": pid, "raw": raw, "expect": "ACCEPT" if ok else "REJECT",
                           "why": " ".join(why.split()), "layer": layer,
                           "prio": prio, "intent": intent})

    def selected(self):
        """Keep at most `limit` probes: drop the highest prio number first,
        latest-added first within a prio. Order of survivors is preserved."""
        keep = list(self.items)
        while len(keep) > self.limit:
            worst = max(p["prio"] for p in keep)
            for idx in range(len(keep) - 1, -1, -1):
                if keep[idx]["prio"] == worst:
                    del keep[idx]
                    break
        return keep

    def write(self, path):
        sel = self.selected()
        with open(path, "w", encoding="ascii", newline="\n") as f:
            for p in sel:
                f.write(json.dumps({"id": p["id"],
                                    "b64": base64.b64encode(p["raw"]).decode("ascii"),
                                    "expect": p["expect"], "why": p["why"]},
                                   ensure_ascii=True) + "\n")
        return sel


# ---------------------------------------------------------------- combinatorics

def pairwise(factors, allowed=lambda partial: True):
    """Greedy, deterministic strength-2 covering array.
    factors: list of (name, [levels]); allowed(partial dict) -> bool.
    Returns a list of dicts name -> level covering every allowed level pair."""
    names = [f[0] for f in factors]
    levels = [f[1] for f in factors]
    nf = len(factors)

    def ok(assign):
        return allowed({names[k]: levels[k][v] for k, v in assign.items()})

    unc = set()
    for i in range(nf):
        for j in range(i + 1, nf):
            for a in range(len(levels[i])):
                for b in range(len(levels[j])):
                    if ok({i: a, j: b}):
                        unc.add((i, a, j, b))
    def key(x, v, k, c):
        return (x, v, k, c) if x < k else (k, c, x, v)

    def fill(seed, order):
        row = dict(seed)
        for k in order:
            if k in row:
                continue
            best, gain_best = None, -1
            for c in range(len(levels[k])):
                trial = dict(row)
                trial[k] = c
                if not ok(trial):
                    continue
                gain = sum(1 for x, v in row.items() if key(x, v, k, c) in unc)
                if gain > gain_best:
                    best, gain_best = c, gain
            row[k] = 0 if best is None else best
        return row

    rows = []
    while unc:
        per_pair = {}
        for (x, _, y, _) in unc:
            per_pair[(x, y)] = per_pair.get((x, y), 0) + 1
        top = max(per_pair.values())
        hard = sorted(fp for fp, c in per_pair.items() if c == top)[:2]
        seeds = sorted(q for q in unc if (q[0], q[2]) in hard)[:32]
        load = [sum(1 for q in unc if k in (q[0], q[2])) for k in range(nf)]
        order = sorted(range(nf), key=lambda k: (-load[k], k))
        best_row, best_cov = None, -1
        for (x, a, y, b) in seeds:
            row = fill({x: a, y: b}, order)
            cov = sum(1 for u in range(nf) for w in range(u + 1, nf)
                      if (u, row[u], w, row[w]) in unc)
            if cov > best_cov:
                best_row, best_cov = row, cov
        for u in range(nf):
            for w in range(u + 1, nf):
                unc.discard((u, best_row[u], w, best_row[w]))
        rows.append({names[k]: levels[k][best_row[k]] for k in range(nf)})
    return rows


def spread(factors, count, offset=0):
    """`count` rows in which factor k takes level (row + offset + k) mod len,
    so that over the rows each factor walks through its levels."""
    rows = []
    for r in range(count):
        rows.append({name: lv[(r + offset + k) % len(lv)]
                     for k, (name, lv) in enumerate(factors)})
    return rows


# ---------------------------------------------------------------- generic family

def json_syntax_family(ps, base, string_path, layer=1, max_bytes=None, prefix=""):
    """Probes for the byte and JSON layers that hold for any contract built on
    'UTF-8 JSON text, no BOM, one object, unique names, RFC 8259 numbers'.
    base: a valid record (dict); string_path: path of a free-text string member
    whose value may hold any characters (used to carry injected bytes)."""
    A = lambda pid, data, why, prio=2: ps.add(prefix + pid, data, why, layer, "A", prio)
    R = lambda pid, data, why, prio=2: ps.add(prefix + pid, data, why, layer, "R", prio)
    pretty = encode(base)
    compact = encode(base, "compact")
    if max_bytes:
        A("size-max", pad(pretty, max_bytes, "inner"), "valid record padded with inner whitespace to exactly the byte limit")
        R("size-over", pad(pretty, max_bytes + 1, "end"), "valid record plus trailing whitespace, one byte over the limit")
    R("bom", b"\xef\xbb\xbf" + pretty, "valid record preceded by a UTF-8 byte-order mark")
    for pid, payload, why in [
        ("utf8-ff", b"\xff", "byte FF inside a string is never valid UTF-8"),
        ("utf8-overlong", b"\xc0\xaf", "overlong two-byte encoding of '/' inside a string"),
        ("utf8-surrogate", b"\xed\xa0\x80", "UTF-8 encoded surrogate U+D800 inside a string"),
        ("utf8-truncated", b"\xe2\x82", "truncated three-byte sequence inside a string"),
        ("utf8-above-max", b"\xf4\x90\x80\x80", "four-byte sequence above U+10FFFF inside a string"),
    ]:
        R(pid, inject(base, string_path, payload), why)
    R("utf16le", render(base).encode("utf-16-le"), "valid record encoded as UTF-16LE without BOM (not UTF-8 JSON)")
    A("ws-all-kinds", b" \t\r\n" + pretty + b"\r\n\t ", "all four JSON whitespace characters before and after the value")
    A("escaped-everything", encode(base, "uescape"),
      "every character of every member name and string value written as a \\u escape")
    R("ws-formfeed", pretty + b"\x0c", "trailing form feed is not JSON whitespace")
    R("ws-nbsp", "\u00a0".encode() + pretty, "leading U+00A0 no-break space is not JSON whitespace")
    R("trail-value", pretty + b"{}", "a second JSON value after the record")
    R("trail-comma", compact[:-1] + b",}", "trailing comma before the closing brace")
    R("top-array", b"[" + compact + b"]", "top-level value is an array holding a valid record")
    R("top-null", b"null", "top-level value is null, not an object")
    R("empty", b"", "empty input")
    R("ctl-tab", inject(base, string_path, b"\t"), "raw TAB character inside a string must be escaped")
    A("ctl-del-c1", mutated(base, string_path, "a\x7fb\x85c"), "raw DEL and U+0085 inside a string are allowed by JSON")
    R("bad-escape", mutated(base, string_path, Raw('"ab\\x41cd"')), "\\x escape is not a JSON escape")
    A("escapes-all", mutated(base, string_path, Raw('"q\\"b\\\\s\\/b\\b\\f\\n\\r\\t\\u00e9\\uD83D\\ude00"')),
      "every JSON escape form including an escaped surrogate pair")
    A("escape-nul", mutated(base, string_path, Raw('"a\\u0000b"')), "escaped U+0000 inside a string is a valid character")
