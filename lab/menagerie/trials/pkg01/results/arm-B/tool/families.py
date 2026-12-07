"""Generic probe families for "a JSON object in raw bytes" contracts.

Every function takes a valid base document (emit.Obj), a render function
(document -> bytes) and the paths a contract model names, and returns probes:
dicts {id, raw, why, intent, layer}. "intent" is the verdict the author
expects; generate.py records the oracle's verdict and selfcheck.py checks
that the two agree.
"""
import calendar
import codecs
import copy
import datetime

from emit import Raw, Obj, DELETE, get_in, set_in, edit, uesc, first_char, pad_ws

A, R = "ACCEPT", "REJECT"
MARK = "~~SLOT~~"


def P(pid, raw, why, intent, layer=1):
    return {"id": pid, "raw": raw, "why": why, "intent": intent, "layer": layer}


def inject(render, base, path, prefix, raw_bytes, suffix=""):
    """Render base with the string at path set to prefix+raw_bytes+suffix,
    where raw_bytes go into the output verbatim (e.g. malformed UTF-8)."""
    out = render(set_in(base, path, prefix + MARK + suffix))
    m = MARK.encode()
    assert out.count(m) == 1
    return out.replace(m, raw_bytes)


def escape_strings(x, pick=None, upper=False):
    """Copy of x with every string value written with \\u escapes."""
    if isinstance(x, str):
        return Raw(uesc(x, pick, upper))
    if isinstance(x, list):
        return [escape_strings(e, pick, upper) for e in x]
    if isinstance(x, Obj):
        return Obj((k, escape_strings(v, pick, upper)) for k, v in x.pairs)
    return x


def escape_keys(x, pick=first_char, upper=False):
    """Copy of x with every member name written with \\u escapes."""
    if isinstance(x, list):
        return [escape_keys(e, pick, upper) for e in x]
    if isinstance(x, Obj):
        return Obj(((Raw(uesc(k, pick, upper)) if isinstance(k, str) else k),
                    escape_keys(v, pick, upper)) for k, v in x.pairs)
    return x


# --------------------------------------------------------------------------
# Rule 1-style: size, BOM, encoding
# --------------------------------------------------------------------------

UTF8_BAD = [
    ("surrogate", b"\xed\xa0\x80", "UTF-8-encoded surrogate U+D800 (ED A0 80)"),
    ("overlong", b"\xe0\x80\xaf", "overlong 3-byte encoding of '/' (E0 80 AF)"),
    ("truncated", b"\xe2\x82", "truncated 3-byte sequence (E2 82) before the closing quote"),
    ("ff", b"\xff", "byte FF, never valid in UTF-8"),
]


def byte_family(base, render, max_bytes, text_path, tag="bytes", skip=()):
    raw = render(base)
    out = [
        P(tag + "-size-max", pad_ws(raw, max_bytes),
          "valid record padded with trailing whitespace to exactly %d bytes" % max_bytes, A),
        P(tag + "-size-over", pad_ws(raw, max_bytes + 1),
          "valid record padded with trailing whitespace to %d bytes" % (max_bytes + 1), R),
        P(tag + "-bom", codecs.BOM_UTF8 + raw, "UTF-8 byte-order mark before a valid record", R),
        P(tag + "-utf16", codecs.BOM_UTF16_LE + raw.decode("utf-8").encode("utf-16-le"),
          "valid record encoded as UTF-16LE with BOM", R),
    ]
    for name, bad, why in UTF8_BAD:
        out.append(P(tag + "-utf8-" + name, inject(render, base, text_path, "ab", bad, "cd"),
                     "free-text member contains " + why, R))
    out.append(P(tag + "-utf8-max-scalar", render(set_in(base, text_path, "a\U0010ffffb")),
                 "free-text member contains U+10FFFF (F4 8F BF BF), valid UTF-8", A))
    return [p for p in out if p["id"][len(tag) + 1:] not in skip]


# --------------------------------------------------------------------------
# Rule 2-style: JSON syntax, duplicates, non-JSON numbers, nesting, escapes
# --------------------------------------------------------------------------

def json_family(base, render, text_path, int_path, int_path2, dup_key, dup_bad, tag="json",
                skip=()):
    raw = render(base)
    good = get_in(base, int_path)
    out = [
        P(tag + "-empty", b"", "empty input", R),
        P(tag + "-null", b"null", "top-level null instead of an object", R),
        P(tag + "-in-array", b"[" + raw + b"]", "valid record wrapped in an array", R),
        P(tag + "-trailing", raw + b"x", "garbage byte after the closing brace", R),
        P(tag + "-truncated", raw[:-1], "final closing brace missing", R),
        P(tag + "-ws", b"\t\r\n " + raw + b" \r\n\t",
          "all four JSON whitespace characters before and after the record", A),
        P(tag + "-formfeed", b"\x0c" + raw, "form feed (not JSON whitespace) before the record", R),
    ]
    v = base[dup_key]
    pos = base.index(dup_key)
    out += [
        P(tag + "-dup-same", render(edit(base, lambda o: o.add(dup_key, copy.deepcopy(v)))),
          "member %r appears twice with the same value" % dup_key, R),
        P(tag + "-dup-bad-first", render(edit(base, lambda o: o.add(dup_key, dup_bad, pos))),
          "member %r twice: first invalid, last valid" % dup_key, R),
        P(tag + "-dup-bad-last", render(edit(base, lambda o: o.add(dup_key, dup_bad))),
          "member %r twice: first valid, last invalid" % dup_key, R),
        P(tag + "-dup-escaped",
          render(edit(base, lambda o: o.add(Raw(uesc(dup_key, first_char)), copy.deepcopy(v)))),
          "member %r repeated with an escaped name that decodes to the same name" % dup_key, R),
        P(tag + "-names-escaped", render(escape_keys(base)),
          "every member name starts with a \\u escape (decodes to the right names)", A),
        P(tag + "-values-escaped", render(escape_strings(base)),
          "every string value written entirely with \\u escapes", A),
        P(tag + "-nan", render(set_in(base, int_path, Raw("NaN"))),
          "integer member is NaN", R),
        P(tag + "-infinity", render(set_in(base, int_path2, Raw("Infinity"))),
          "integer member is Infinity", R),
        P(tag + "-leading-zero", render(set_in(base, int_path, Raw("0%d" % good))),
          "integer written with a leading zero (not JSON)", R),
        P(tag + "-huge-int", render(set_in(base, int_path, Raw("1" + "0" * 4999))),
          "integer member with 5000 digits", R),
        P(tag + "-deep-array", render(set_in(base, text_path, Raw("[" * 5000 + "]" * 5000))),
          "member value is an array nested 5000 deep", R),
        P(tag + "-deep-unclosed", b'{"a":' * 6000, "6000 nested unclosed objects", R),
        P(tag + "-raw-tab", render(set_in(base, text_path, Raw('"a\tb"'))),
          "raw TAB inside a string (must be escaped)", R),
        P(tag + "-raw-del-nel-ls", render(set_in(base, text_path, "a\x7f\u0085 b")),
          "raw DEL, U+0085 and U+2028 inside a string (all allowed)", A),
        P(tag + "-bad-escape", render(set_in(base, text_path, Raw('"a\\x41b"'))),
          "invalid escape \\x41 inside a string", R),
        P(tag + "-all-escapes",
          render(set_in(base, text_path, Raw('"\\"\\\\\\/\\b\\f\\n\\r\\t\\u0041\\u00e9\\u0000"'))),
          "every JSON escape incl. \\u0000 inside a string", A),
    ]
    return [p for p in out if p["id"][len(tag) + 1:] not in skip]


# --------------------------------------------------------------------------
# Members
# --------------------------------------------------------------------------

def member_family(base, render, required, optional, tag="member"):
    out = []
    for k in required:
        out.append(P("%s-missing-%s" % (tag, k), render(set_in(base, (k,), DELETE)),
                     "required member %r missing" % k, R))
    out.append(P(tag + "-unknown", render(edit(base, lambda o: o.add("comment", "x"))),
                 "unknown extra member 'comment'", R))

    def drop_opt(o):
        for k in optional:
            if k in o:
                del o[k]
    out.append(P(tag + "-no-optional", render(edit(base, drop_opt)),
                 "all optional members absent", A))
    for k in optional:
        out.append(P("%s-null-%s" % (tag, k), render(set_in(base, (k,), None)),
                     "optional member %r is null" % k, R))
    return out


# --------------------------------------------------------------------------
# Field kinds
# --------------------------------------------------------------------------

def values(base, render, path, items, tag):
    """items: (suffix, value, intent, why)."""
    return [P("%s-%s" % (tag, s), render(set_in(base, path, v)), why, it)
            for s, v, it, why in items]


def int_field(base, render, path, lo, hi, tag, variants):
    cur = get_in(base, path)
    table = {
        "below": (lo - 1, R, "one below the minimum %d" % lo),
        "lo": (lo, A, "minimum %d" % lo),
        "hi": (hi, A, "maximum %d" % hi),
        "above": (hi + 1, R, "one above the maximum %d" % hi),
        "neg1": (-1, R, "-1"),
        "negzero": (Raw("-0"), A, "-0 (an integer, value 0)"),
        "float": (Raw("%d.0" % cur), R, "%d.0 (fraction part, not an integer)" % cur),
        "exp": (Raw("%de0" % cur), R, "%de0 (exponent part, not an integer)" % cur),
        "bool": (True, R, "true instead of an integer"),
        "string": (str(cur), R, "integer written as a string"),
        "overflow": (Raw("1e400"), R, "1e400 (overflows a double, has exponent)"),
    }
    return values(base, render, path,
                  [(k,) + table[k] for k in variants], tag)


def enum_field(base, render, path, allowed, tag):
    cur = get_in(base, path)
    items = [("is-" + v.lower(), v, A, "allowed value %s" % v) for v in allowed if v != cur]
    items += [
        ("lower", cur.lower(), R, "allowed value in lower case"),
        ("trail-space", cur + " ", R, "allowed value with a trailing space"),
        ("prefix", cur[:-1], R, "allowed value missing its last character"),
        ("array", [cur], R, "allowed value wrapped in an array"),
    ]
    return values(base, render, path, items, tag)


SUPERSCRIPT = "⁰¹²³⁴⁵⁶⁷⁸⁹"


def date_field(base, render, path, lo, hi, tag):
    """YYYY-MM-DD real Gregorian date within [lo, hi] (datetime.date)."""
    cur = get_in(base, path)
    y, m, d = (int(x) for x in cur.split("-"))
    years = range(lo.year, hi.year + 1)
    leap = next(yy for yy in years if calendar.isleap(yy))
    common = y if not calendar.isleap(y) else next(yy for yy in years if not calendar.isleap(yy))
    day = datetime.timedelta(days=1)
    items = [
        ("lo", lo.isoformat(), A, "first allowed date"),
        ("lo-1", (lo - day).isoformat(), R, "day before the first allowed date"),
        ("hi", hi.isoformat(), A, "last allowed date"),
        ("hi+1", (hi + day).isoformat(), R, "day after the last allowed date"),
        ("leap", "%d-02-29" % leap, A, "29 February of leap year %d" % leap),
        ("feb29", "%d-02-29" % common, R, "29 February of common year %d" % common),
        ("feb30", "%d-02-30" % leap, R, "30 February of leap year %d" % leap),
        ("apr31", "%d-04-31" % common, R, "31 April"),
        ("aug31", "%d-08-31" % common, A, "31 August (second 31-day month in a row)"),
        ("m13", "%d-13-01" % y, R, "month 13"),
        ("d00", "%d-%02d-00" % (y, m), R, "day 00"),
        ("d32", "%d-%02d-32" % (y, m), R, "day 32"),
        ("basic", "%d%02d%02d" % (y, m, d), R, "ISO basic format without hyphens"),
        ("slash", "%d/%02d/%02d" % (y, m, d), R, "slashes instead of hyphens"),
        ("newline", cur + "\n", R, "valid date followed by a newline"),
        ("number", Raw("%d%02d%02d" % (y, m, d)), R, "date as a JSON number"),
    ]
    if m < 10:
        items += [
            ("unpadded", "%d-%d-%02d" % (y, m, d), R, "month without leading zero"),
            ("plus", "%d-+%d-%02d" % (y, m, d), R, "month written with a plus sign"),
            ("superscript", "%d-0%s-%02d" % (y, SUPERSCRIPT[m], d), R,
             "superscript digit in the month (isdigit() true, int() fails)"),
        ]
    return values(base, render, path, items, tag)


def text_len_field(base, render, path, max_len, tag):
    """String of at most max_len code points (after escape decoding)."""
    n = max_len
    items = [
        ("empty", "", A, "empty string"),
        ("max-ascii", "a" * n, A, "%d ASCII characters" % n),
        ("over-ascii", "a" * (n + 1), R, "%d ASCII characters" % (n + 1)),
        ("max-2byte", "é" * n, A, "%d two-byte characters (%d bytes)" % (n, 2 * n)),
        ("max-astral", "\U0001f600" * n, A,
         "%d non-BMP characters (%d UTF-16 units)" % (n, 2 * n)),
        ("over-astral", "\U0001f600" * (n + 1), R, "%d non-BMP characters" % (n + 1)),
        ("max-pair-escapes", Raw('"' + "\\ud83d\\ude00" * n + '"'), A,
         "%d non-BMP characters written as surrogate-pair escapes" % n),
        ("over-combining", "a" * (n - 1) + "é", R,
         "%d code points (NFC would make it %d)" % (n + 1, n)),
        ("number", 42, R, "number instead of a string"),
    ]
    return values(base, render, path, items, tag)
