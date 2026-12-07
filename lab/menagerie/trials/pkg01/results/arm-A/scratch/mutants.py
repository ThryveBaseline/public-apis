"""Scratch: simulated faulty verifiers, to see which ones the probe set exposes."""
import base64, json, os, sys, re, copy
ARM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ARM, "tool"))
import altoracle as A
from altoracle import alt_verify, _check

def doc_of(raw):
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=A._pairs, parse_constant=A._constant, parse_float=A._NonInteger)
    except Exception:
        return None

def with_doc_change(raw, fn):
    """verdict of the reference on a doc changed by fn (None if unparsable)."""
    if len(raw) > 32768 or raw[:3] == b"\xef\xbb\xbf": return False
    d = doc_of(raw)
    if d is None: return False
    d = fn(copy.deepcopy(d))
    return _check(d) if d is not None else False

def lenient_json(raw, **kw):
    try: d = json.loads(raw, **kw)
    except Exception: return False
    def fix(v):
        if isinstance(v, float): return A._NonInteger(repr(v))
        if isinstance(v, dict): return {k: fix(x) for k, x in v.items()}
        if isinstance(v, list): return [fix(x) for x in v]
        return v
    return _check(fix(d))

def stops(d): return d.get("stops") if isinstance(d, dict) else None

M = {}
M["json.loads(bytes)"] = lambda raw: len(raw) <= 32768 and lenient_json(raw, object_pairs_hook=A._pairs, parse_constant=A._constant)
M["no-dup-check"] = lambda raw: len(raw) <= 32768 and raw[:3] != b"\xef\xbb\xbf" and lenient_json(raw.decode("utf-8", "strict") if True else raw, parse_constant=A._constant) if A.alt_verify.__name__ else 0
def intfloat(raw):
    if len(raw) > 32768 or raw[:3] == b"\xef\xbb\xbf": return False
    try: d = json.loads(raw.decode(), object_pairs_hook=A._pairs, parse_constant=A._constant)
    except Exception: return False
    def fix(v):
        if isinstance(v, float) and v.is_integer(): return int(v)
        if isinstance(v, float): return A._NonInteger("x")
        if isinstance(v, dict): return {k: fix(x) for k, x in v.items()}
        if isinstance(v, list): return [fix(x) for x in v]
        return v
    return _check(fix(d))
M["integral-float-ok"] = intfloat
def boolint(raw):
    def fix(d):
        def f(v):
            if v is True: return 1
            if v is False: return 0
            if isinstance(v, dict): return {k: f(x) for k, x in v.items()}
            if isinstance(v, list): return [f(x) for x in v]
            return v
        return f(d)
    return with_doc_change(raw, fix)
M["bool-is-int"] = boolint
def sid_dollar(raw):
    def fix(d):
        s = d.get("service_id")
        if isinstance(s, str) and re.match(r"^[A-Z]{2}[0-9]{4}$", s): d["service_id"] = s.strip()
        return d
    return with_doc_change(raw, fix)
M["sid-regex-$"] = sid_dollar
def strptime_date(raw):
    import datetime
    def fix(d):
        s = d.get("service_date")
        try:
            dt = datetime.datetime.strptime(s, "%Y-%m-%d").date(); d["service_date"] = dt.isoformat()
        except Exception: pass
        return d
    return with_doc_change(raw, fix)
M["date-strptime"] = strptime_date
def res_vs_1200(raw):
    def fix(d):
        r = d.get("reserved"); c = d.get("capacity")
        if type(r) is int and type(c) is int and c < r <= 1200: d["reserved"] = c
        return d
    return with_doc_change(raw, fix)
M["reserved<=1200"] = res_vs_1200
def dwell_lt15(raw):
    v = alt_verify(raw)
    if not v: return v
    d = doc_of(raw)
    for s in d["stops"][1:-1]:
        a = int(s["arr"][:2]) * 60 + int(s["arr"][3:]); b = int(s["dep"][:2]) * 60 + int(s["dep"][3:])
        if b - a >= 15: return False
    return True
M["dwell<15"] = dwell_lt15
def order_ge(raw):
    def fix(d):
        st = stops(d)
        if isinstance(st, list):
            for i in range(1, len(st)):
                try:
                    if st[i]["arr"] == st[i-1]["dep"]:
                        st[i-1]["dep"] = "%02d:%02d" % divmod(int(st[i-1]["dep"][:2])*60+int(st[i-1]["dep"][3:])-1, 60)
                except Exception: pass
        return d
    return with_doc_change(raw, fix)
M["order>=(equal ok)"] = order_ge
def adjacent_distinct(raw):
    def fix(d):
        st = stops(d)
        if isinstance(st, list) and all(isinstance(s, dict) for s in st):
            seen = {}
            for i, s in enumerate(st):
                c = s.get("code")
                if isinstance(c, str) and c in seen and seen[c] != i - 1 and len(c) == 3:
                    s["code"] = "Q%02d" % i if False else "QX" + chr(65 + i % 26)
                if isinstance(c, str): seen[c] = i
        return d
    return with_doc_change(raw, fix)
M["distinct-adjacent-only"] = adjacent_distinct
def canc_first_only(raw):
    def fix(d):
        c = d.get("cancelled")
        if isinstance(c, list) and len(c) > 1: d["cancelled"] = c[:1]
        return d
    return with_doc_change(raw, fix)
M["cancelled-first-elem-only"] = canc_first_only
def notes_bytes(raw):
    v = alt_verify(raw)
    d = doc_of(raw)
    if v and isinstance(d.get("notes"), str) and len(d["notes"].encode("utf-8")) > 200: return False
    return v
M["notes-bytes"] = notes_bytes
def notes_utf16(raw):
    v = alt_verify(raw)
    d = doc_of(raw)
    if v and isinstance(d.get("notes"), str) and len(d["notes"].encode("utf-16-le")) // 2 > 200: return False
    return v
M["notes-utf16"] = notes_utf16
def notes_strip(raw):
    def fix(d):
        if isinstance(d.get("notes"), str): d["notes"] = d["notes"].strip()
        return d
    return with_doc_change(raw, fix)
M["notes-strip"] = notes_strip
def stops25(raw):
    def fix(d):
        st = stops(d)
        if isinstance(st, list) and len(st) == 25: d["stops"] = st[:23] + st[24:]
        return d
    return with_doc_change(raw, fix)
M["stops<=25"] = stops25
def plat0(raw):
    def fix(d):
        st = stops(d)
        if isinstance(st, list):
            for s in st:
                if isinstance(s, dict) and s.get("platform") == 0 and type(s.get("platform")) is int: s["platform"] = 1
        return d
    return with_doc_change(raw, fix)
M["platform-0-ok"] = plat0
M["size>=32768"] = lambda raw: len(raw) < 32768 and alt_verify(raw)
def missing_arr_null(raw):
    def fix(d):
        st = stops(d)
        if isinstance(st, list):
            for s in st:
                if isinstance(s, dict):
                    s.setdefault("arr", None); s.setdefault("dep", None)
        return d
    return with_doc_change(raw, fix)
M["missing-arr-is-null"] = missing_arr_null
M["strip-before-parse"] = lambda raw: alt_verify(raw.decode("utf-8", "replace").strip().encode()) if raw[:3] != b"\xef\xbb\xbf" else False
M["utf8-replace"] = lambda raw: alt_verify(raw.decode("utf-8", "replace").encode("utf-8"))
def surrogatepass(raw):
    try: t = raw.decode("utf-8", "surrogatepass")
    except Exception: return False
    return alt_verify(t.encode("utf-8", "replace")) if "\ud800" not in t else alt_verify(t.replace("\ud800", "x").encode())
M["utf8-surrogatepass"] = surrogatepass
def n24_skip_last_dup(raw):
    def fix(d):
        st = stops(d)
        if isinstance(st, list) and len(st) == 24 and isinstance(st[-1], dict): st[-1]["code"] = "QQZ" if st[-1].get("code") in [s.get("code") for s in st[:-1] if isinstance(s, dict)] else st[-1].get("code")
        return d
    return with_doc_change(raw, fix)
M["pair:n24-last-dup-ok"] = n24_skip_last_dup
def cap1200_res(raw):
    def fix(d):
        if d.get("capacity") == 1200 and type(d.get("reserved")) is int and d["reserved"] > 1200: d["reserved"] = 1200
        return d
    return with_doc_change(raw, fix)
M["pair:cap1200-res-unchecked"] = cap1200_res
def canc_no_res(raw):
    v = alt_verify(raw); d = doc_of(raw)
    if v and "cancelled" in d and "reserved" not in d: return False
    return v
M["pair:canc-without-res-rejected"] = canc_no_res
def notes_present_skip_canc(raw):
    def fix(d):
        if "notes" in d and "cancelled" in d and isinstance(d["cancelled"], list):
            st = stops(d)
            mids = [s["code"] for s in st[1:-1]] if isinstance(st, list) and all(isinstance(s, dict) for s in st) else []
            d["cancelled"] = mids[:1] or d["cancelled"]
        return d
    return with_doc_change(raw, fix)
M["pair:notes-skips-canc-check"] = notes_present_skip_canc
def edge_time(raw):
    v = alt_verify(raw); d = doc_of(raw)
    if v and d["stops"][0]["dep"] == "00:00" and d["stops"][-1]["arr"] == "23:59": return False
    return v
M["pair:first0000-last2359-rejected"] = edge_time
def leap_max(raw):
    v = alt_verify(raw); d = doc_of(raw)
    if v and d["service_date"] == "2028-02-29" and d["capacity"] == 1200: return False
    return v
M["pair:leap-and-cap1200-rejected"] = leap_max

probes = [json.loads(l) for l in open(os.path.join(ARM, "probes.jsonl"))]
total = 0
for name, fn in M.items():
    hits = []
    for o in probes:
        raw = base64.b64decode(o["b64"])
        try: got = "ACCEPT" if fn(raw) else "REJECT"
        except Exception as e: got = "CRASH"
        if got != o["expect"]: hits.append(o["id"])
    total += bool(hits)
    print("%-32s %3d findings  %s" % (name, len(hits), ", ".join(hits[:4])))
print("exposed %d of %d simulated faults" % (total, len(M)))
