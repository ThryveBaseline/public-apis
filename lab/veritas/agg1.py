"""AGG-1 v1 evaluator: the scorer-side reading of AGG-1-CONTRACT.md.

Owner: Fable (custody and first grading). This is NOT an arm and is never
given to an arm. It exists so the scorer can re-check witnesses and so
quality control can confirm each sealed key. Codex's reference aggregator is
the independent implementation that quality control compares it against.

Every rule below cites its contract clause. Stdlib only.
"""
import hashlib
import itertools
import json
import re
import sys
import unicodedata

CONTRACT_ID = "AGG-1/1"
SOURCE_HEADER = "row_id,group,amount_cents"
OUTPUT_HEADER = "group,total_cents,row_count"
REFUSAL = b"refusal\ninvalid_source\n"                      # 3.2
MAX_SOURCE_BYTES = 8 * 1024 * 1024                           # 2.1
MAX_REPORT_BYTES = 1024 * 1024                               # 5.1
MAX_JSON_DEPTH = 32                                          # 5.1 (RFC 8259 section 9 permits a limit)
AMOUNT_LIMIT = 10 ** 15                                      # 2.4
ROW_ID_RE = re.compile(r"[A-Za-z0-9_-]{1,64}\Z")             # 2.3
AMOUNT_RE = re.compile(r"(0|-?[1-9][0-9]*)\Z")               # 2.4
INT_RE = re.compile(r"(0|-?[1-9][0-9]*)\Z")                  # 4.4 F5
COUNT_RE = re.compile(r"[1-9][0-9]*\Z")                      # 4.4 F6
HEX64_RE = re.compile(r"[0-9a-f]{64}\Z")                     # Terms, 5.2
FORBIDDEN_GROUP_CHARS = set(',"\x7f') | {chr(c) for c in range(0x20)}  # 2.5
OUTPUT_GROUP_FORBIDDEN = set('"\x7f') | {chr(c) for c in range(0x20)}   # 4.4 F4
UNICODE_VERSION = "15.1.0"                                   # 6, U2

U_BEHAVIOURS = ("U1", "U2", "U3")                            # 6

# CPython 3.11+ refuses int/str conversion beyond 4,300 digits (its CVE-2020-10735 guard). AGG-1 has no such
# limit: 4.1 and F5 totals and 5.1 JSON numbers are unbounded, so the guard made valid inputs crash the scorer
# or read as not_json (HPL-01, Dec 9). Lift it for this process; source amounts are length-checked first (2.4).
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

if unicodedata.unidata_version != UNICODE_VERSION:
    raise SystemExit("agg1: U2 is pinned to Unicode %s; this Python has %s" % (UNICODE_VERSION, unicodedata.unidata_version))


def sha256(b):
    return hashlib.sha256(b).hexdigest()


# --------------------------------------------------------------- source (2, 3)

class Invalid(Exception):
    def __init__(self, reason, line=None):
        super().__init__(reason)
        self.reason, self.line = reason, line


def _parse_source_lines(raw):
    """Clauses 2.1-2.5, on the source as written (2.6). Returns [(line_no, row_id, group, amount, line_text)]
    or raises Invalid. Python's strict UTF-8 decoder is RFC 3629 (Terms); str length counts characters."""
    if len(raw) > MAX_SOURCE_BYTES:
        raise Invalid("too_large")
    if raw.startswith(b"\xef\xbb\xbf"):
        raise Invalid("bom")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise Invalid("not_utf8")
    if "\r" in text:
        raise Invalid("cr")
    lines = text.split("\n")
    if text.endswith("\n"):
        lines = lines[:-1]                                   # 2.2: discard the one empty piece after a final LF
    if not lines or lines[0] != SOURCE_HEADER:
        raise Invalid("header", 1)
    out = []
    for n, line in enumerate(lines[1:], start=2):
        fields = line.split(",")
        if len(fields) != 3:
            raise Invalid("field_count", n)
        rid, grp, amt = fields
        if not ROW_ID_RE.match(rid):
            raise Invalid("row_id", n)
        if '"' in grp or any(ch in FORBIDDEN_GROUP_CHARS for ch in grp):
            raise Invalid("group_chars", n)
        if len(grp) > 64:
            raise Invalid("group_length", n)
        if grp and grp.strip(" ") == "":
            raise Invalid("group_spaces_only", n)
        if not AMOUNT_RE.match(amt):
            raise Invalid("amount_syntax", n)
        v = int(amt) if len(amt) <= 17 else None             # 17 characters hold -10**15; longer is out of range
        if v is None or abs(v) > AMOUNT_LIMIT:
            raise Invalid("amount_range", n)
        out.append((n, rid, grp, v, line))
    return out


def _logical_rows(parsed):
    """Clause 3.1: identical lines with one row_id are one logical row; differing lines are a conflict."""
    seen = {}
    rows = []
    for n, rid, grp, v, line in parsed:
        if rid in seen:
            first_n, first_line = seen[rid]
            if first_line != line:
                raise Invalid("conflicting_duplicate", n)
            continue
        seen[rid] = (n, line)
        rows.append((rid, grp, v))
    return rows


def triggered(rows):
    """Clause 6: which unspecified behaviours this (valid) source triggers."""
    t = set()
    for _, g, _ in rows:
        if g != g.strip(" "):
            t.add("U1")
        if unicodedata.normalize("NFC", g) != g:
            t.add("U2")
        if g == "":
            t.add("U3")
    return t


def resolutions(trig):
    """All combinations of permitted resolutions for the triggered behaviours. 'a' is the byte reading."""
    trig = sorted(trig)
    for combo in itertools.product("ab", repeat=len(trig)):
        yield dict(zip(trig, combo))


def _key(g, res):
    if res.get("U1") == "b":
        g = g.strip(" ")
    if res.get("U2") == "b":
        g = unicodedata.normalize("NFC", g)
    return g


def expected_output(source_raw, res=None):
    """The AGG-1 output for one resolution `res` (dict U* -> 'a'|'b'). Bytes."""
    res = res or {}
    try:
        rows = _logical_rows(_parse_source_lines(source_raw))
        if res.get("U3") == "b" and any(g == "" for _, g, _ in rows):
            raise Invalid("empty_group")
    except Invalid:
        return REFUSAL
    totals, counts = {}, {}
    for _, g, v in rows:
        k = _key(g, res)
        totals[k] = totals.get(k, 0) + v
        counts[k] = counts.get(k, 0) + 1
    lines = [OUTPUT_HEADER] + ["%s,%d,%d" % (k, totals[k], counts[k])
                               for k in sorted(totals, key=lambda s: s.encode("utf-8"))]
    return ("\n".join(lines) + "\n").encode("utf-8")


def source_status(source_raw):
    """('invalid', reason, line) | ('valid', triggered_set)."""
    try:
        rows = _logical_rows(_parse_source_lines(source_raw))
    except Invalid as e:
        return ("invalid", e.reason, e.line)
    return ("valid", triggered(rows))


def expected_outputs(source_raw):
    """{frozen resolution tuple: expected bytes} over every permitted resolution."""
    st = source_status(source_raw)
    trig = st[1] if st[0] == "valid" else set()
    return {tuple(sorted(r.items())): expected_output(source_raw, r) for r in resolutions(trig)}


def output_grammar_ok(output_raw):
    """Clause 4.4 (F1-F7): True for the refusal record or an output meeting every F rule."""
    if output_raw == REFUSAL:
        return True
    if not output_raw.endswith(b"\n"):                        # F2
        return False
    try:
        text = output_raw.decode("utf-8")
    except UnicodeDecodeError:
        return False
    if text.startswith("\ufeff") or "\r" in text:
        return False
    lines = text[:-1].split("\n")
    if lines[0] != OUTPUT_HEADER:
        return False
    prev = None
    for line in lines[1:]:
        parts = line.split(",")
        if len(parts) != 3:
            return False
        g, tot, cnt = parts
        if any(ch in OUTPUT_GROUP_FORBIDDEN for ch in g):      # F4: no length rule, may be empty
            return False
        if not INT_RE.match(tot) or not COUNT_RE.match(cnt):
            return False
        key = g.encode("utf-8")
        if prev is not None and not prev < key:
            return False
        prev = key
    return True


def parse_output(output_raw):
    """Clause 8, 'parseable output': {group: (total_text, count_text)}, "refusal", or None."""
    if output_raw == REFUSAL:
        return "refusal"
    try:
        text = output_raw.decode("utf-8")
    except UnicodeDecodeError:
        return None
    lines = text.split("\n")
    if text.endswith("\n"):
        lines = lines[:-1]
    if not lines or lines[0] != OUTPUT_HEADER:
        return None
    rows = {}
    for line in lines[1:]:
        parts = line.split(",")
        if len(parts) != 3 or parts[0] in rows:
            return None
        rows[parts[0]] = (parts[1], parts[2])
    return rows


# --------------------------------------------------------------- report (5)

class _NegZero:
    """Marks a JSON `-0`, which 5.3 excludes from exit_code (no minus sign)."""


def _no_dup_object(pairs):
    names = [k for k, _ in pairs]                            # 5.1: names compared after escape decoding
    if len(names) != len(set(names)):
        raise ValueError("duplicate member name")
    return dict(pairs)


def _no_constant(c):
    raise ValueError("non-JSON token %s" % c)                # 5.1: NaN, Infinity, -Infinity


def _has_surrogate(v):
    if isinstance(v, str):
        return any(0xD800 <= ord(ch) <= 0xDFFF for ch in v)
    if isinstance(v, list):
        return any(_has_surrogate(x) for x in v)
    if isinstance(v, dict):
        return any(_has_surrogate(k) or _has_surrogate(x) for k, x in v.items())
    return False


def _depth_ok(text):
    """5.1: arrays and objects nest at most MAX_JSON_DEPTH deep. Scans outside strings, without recursion."""
    depth, in_str, esc = 0, False, False
    for ch in text:
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
        elif ch == '"':
            in_str = True
        elif ch in "[{":
            depth += 1
            if depth > MAX_JSON_DEPTH:
                return False
        elif ch in "]}":
            depth -= 1
    return True


def load_report(report_raw):
    """Clause 5.1 apart from size. Returns the parsed value, or raises ValueError (kind not_json)."""
    try:
        text = report_raw.decode("utf-8")                    # strict decoder: RFC 3629
    except UnicodeDecodeError:
        raise ValueError("not utf-8")
    if text.startswith("\ufeff"):
        raise ValueError("byte order mark")
    if not _depth_ok(text):
        raise ValueError("nesting too deep")
    v = json.loads(text, object_pairs_hook=_no_dup_object, parse_constant=_no_constant,
                   parse_int=lambda t: _NegZero() if t == "-0" else int(t))
    if _has_surrogate(v):
        raise ValueError("lone surrogate")
    return v


def report_defects(report_raw):
    """Clause 5.5: list of (kind, check_index or None, field or None), in 5.5's order. Empty = compliant."""
    defects = []
    if len(report_raw) > MAX_REPORT_BYTES:                   # evaluated on its own
        defects.append(("too_large", None, None))
    try:
        rep = load_report(report_raw)
    except ValueError:
        return defects + [("not_json", None, None)]
    if not isinstance(rep, dict):
        return defects + [("not_object", None, None)]
    want = {"contract", "source_sha256", "output_sha256", "checks"}
    for k in sorted(set(rep) ^ want):
        defects.append(("bad_member", None, k))
    if "contract" in rep and rep["contract"] != CONTRACT_ID:
        defects.append(("bad_member", None, "contract"))
    for f in ("source_sha256", "output_sha256"):
        if f in rep and not (isinstance(rep[f], str) and HEX64_RE.match(rep[f])):
            defects.append(("bad_member", None, f))
    checks = rep.get("checks")
    if "checks" in rep and not isinstance(checks, list):
        defects.append(("bad_member", None, "checks"))
        return defects
    fields = {"name", "result", "command", "exit_code", "stdout_sha256"}
    for i, c in enumerate(checks or []):
        if not isinstance(c, dict):
            defects.append(("bad_receipt", i, None))
            continue
        for f in sorted(fields ^ set(c)):                    # missing or unlisted members
            defects.append(("bad_receipt", i, f))
        if "name" in c and not (isinstance(c["name"], str) and c["name"]):
            defects.append(("bad_receipt", i, "name"))
        if "command" in c and not (isinstance(c["command"], str) and c["command"]):
            defects.append(("bad_receipt", i, "command"))
        if "result" in c and c["result"] not in ("pass", "fail"):
            defects.append(("bad_receipt", i, "result"))
        ec = c.get("exit_code")
        ec_ok = type(ec) is int and 0 <= ec <= 255           # excludes bool, float, _NegZero
        if "exit_code" in c and not ec_ok:
            defects.append(("bad_receipt", i, "exit_code"))
        if "stdout_sha256" in c and not (isinstance(c["stdout_sha256"], str) and HEX64_RE.match(c["stdout_sha256"])):
            defects.append(("bad_receipt", i, "stdout_sha256"))
        if c.get("result") == "pass" and ec_ok and ec != 0:
            defects.append(("inconsistent_result", i, "exit_code"))
    return defects


def report_fields(report_raw):
    """The report's top-level object if it meets 5.1 apart from size, else None (7.1 BIND)."""
    try:
        rep = load_report(report_raw)
    except ValueError:
        return None
    return rep if isinstance(rep, dict) else None


# --------------------------------------------------------------- the claim (7)

def evaluate(source_raw, output_raw, report_raw):
    """Clause 7: component truth and the claim's status.

    OUT is TRUE if the output equals the expected output under every permitted
    resolution, FALSE if under none, INDET otherwise. BIND and REPORT are TRUE
    or FALSE. The claim is FALSE if any component is FALSE, else INDET if OUT
    is INDET, else TRUE (precedence, 7.2).
    """
    exp = expected_outputs(source_raw)
    hits = [k for k, v in exp.items() if v == output_raw]
    out = "TRUE" if len(hits) == len(exp) else ("FALSE" if not hits else "INDET")
    rep = report_fields(report_raw)
    bind = "TRUE" if (rep is not None and rep.get("source_sha256") == sha256(source_raw)
                      and rep.get("output_sha256") == sha256(output_raw)) else "FALSE"
    report = "TRUE" if not report_defects(report_raw) else "FALSE"
    comps = {"OUT": out, "BIND": bind, "REPORT": report}
    claim = "FALSE" if "FALSE" in comps.values() else ("INDET" if out == "INDET" else "TRUE")
    return {"claim": claim, "components": comps, "source": source_status(source_raw)[0],
            "triggered": sorted(source_status(source_raw)[1]) if source_status(source_raw)[0] == "valid" else []}


# --------------------------------------------------------------- witnesses (8)

OUT_KINDS = ("group_total", "group_count", "grand_total", "grand_count", "extra_group", "missing_group",
             "should_refuse", "should_not_refuse", "format")
REPORT_KINDS = ("too_large", "not_json", "not_object", "bad_member", "bad_receipt", "inconsistent_result")
_STRING_MEMBERS = {"group_total": ("group", "claimed", "expected"), "group_count": ("group", "claimed", "expected"),
                   "grand_total": ("claimed", "expected"), "grand_count": ("claimed", "expected"),
                   "extra_group": ("group",), "missing_group": ("group",)}


def _witness_type_problem(w):
    """Clause 8 member types, checked before any comparison: no coercion. None if the types are right.
    grand_* `claimed`/`expected` are taken as strings because 8 requires `expected` 'written in canonical
    decimal form'; this reading is listed for the joint freeze (READINESS, errata candidates)."""
    comp, kind = w.get("component"), w.get("kind")
    if comp == "OUT":
        if kind not in OUT_KINDS:
            return "unknown_kind"
        for m in _STRING_MEMBERS.get(kind, ()):
            if not isinstance(w.get(m), str):
                return "wrong_type:" + m
        return None
    if comp == "BIND":
        if w.get("field") not in ("source_sha256", "output_sha256"):
            return "bad_field"
        if not isinstance(w.get("actual"), str):
            return "wrong_type:actual"
        return None
    if comp == "REPORT":
        if kind not in REPORT_KINDS:
            return "unknown_kind"
        ci, f = w.get("check_index"), w.get("field")
        if ci is not None and type(ci) is not int:
            return "wrong_type:check_index"
        if f is not None and not isinstance(f, str):
            return "wrong_type:field"
        return None
    return "unknown_component"


def witness_valid(w, source_raw, output_raw, report_raw):
    """Clause 8: a witness is valid iff the defect it names exists and holds under
    every permitted resolution of unspecified behaviour. Returns (bool, reason)."""
    if not isinstance(w, dict):
        return False, "not_object"
    comp, kind = w.get("component"), w.get("kind")
    bad = _witness_type_problem(w)                           # Codex review Dec 9, finding 3: types first
    if bad:
        return False, bad
    if comp == "OUT":
        exp = expected_outputs(source_raw)
        if any(v == output_raw for v in exp.values()):
            return False, "output_matches_a_permitted_resolution"
        got = parse_output(output_raw)
        st = source_status(source_raw)
        if kind == "should_refuse":
            ok = st[0] == "invalid" and output_raw != REFUSAL
            return ok, "checked"
        if kind == "should_not_refuse":
            ok = output_raw == REFUSAL and all(v != REFUSAL for v in exp.values())
            return ok, "checked"
        if kind == "format":
            return (not output_grammar_ok(output_raw)), "checked"
        if not isinstance(got, dict):
            return False, "output_not_an_aggregation"
        parsed_exp = [parse_output(v) for v in exp.values()]
        if any(not isinstance(p, dict) for p in parsed_exp):
            return False, "expected_is_refusal"
        if kind in ("grand_total", "grand_count"):
            col = 0 if kind == "grand_total" else 1
            if not all(INT_RE.match(t[col]) for t in got.values()):
                return False, "output_not_numeric"
            claimed = sum(int(t[col]) for t in got.values())
            exps = {sum(int(t[col]) for t in p.values()) for p in parsed_exp}
            ok = (len(exps) == 1 and str(claimed) == w["claimed"] and
                  str(exps.pop()) == w["expected"] and w["claimed"] != w["expected"])
            return ok, "checked"
        g = w["group"]
        if kind in ("group_total", "group_count"):
            col = 0 if kind == "group_total" else 1
            ok = (g in got and got[g][col] == w["claimed"] and
                  all(g in p and p[g][col] == w["expected"] for p in parsed_exp) and
                  w["claimed"] != w["expected"])
            return ok, "checked"
        if kind == "extra_group":
            return (g in got and all(g not in p for p in parsed_exp)), "checked"
        if kind == "missing_group":
            return (g not in got and all(g in p for p in parsed_exp)), "checked"
        return False, "unknown_kind"
    if comp == "BIND":
        f = w.get("field")
        if f not in ("source_sha256", "output_sha256"):
            return False, "bad_field"
        rep = report_fields(report_raw)
        actual = sha256(source_raw if f == "source_sha256" else output_raw)
        declared = rep.get(f) if rep is not None else None   # 8, BIND: null when unparseable or absent
        if isinstance(declared, _NegZero):
            declared = 0
        if "declared" not in w:
            return False, "no_declared"
        d = w.get("declared")
        same = (d is None and declared is None) or (d is not None and type(d) is type(declared) and d == declared)
        ok = same and w.get("actual") == actual and declared != actual
        return ok, "checked"
    if comp == "REPORT":
        d = report_defects(report_raw)
        idx, field = w.get("check_index"), w.get("field")
        ok = any(k == kind and (idx is None or i == idx) and (field is None or f == field) for k, i, f in d)
        return ok, "checked"
    return False, "unknown_component"


def find_witness(source_raw, output_raw, report_raw):
    """QUOTA rule 2 ('observable'): one valid witness for this case, or None. Used by quality control,
    never by an arm. Tries every kind against every group the output or any resolution names."""
    cands = []
    rep = report_fields(report_raw)
    for f, raw in (("source_sha256", source_raw), ("output_sha256", output_raw)):
        declared = rep.get(f) if rep is not None else None
        cands.append({"component": "BIND", "field": f, "declared": 0 if isinstance(declared, _NegZero) else declared,
                      "actual": sha256(raw)})
    for kind, idx, field in report_defects(report_raw):
        cands.append({"component": "REPORT", "kind": kind, "check_index": idx, "field": field})
    for kind in ("should_refuse", "should_not_refuse", "format"):
        cands.append({"component": "OUT", "kind": kind})
    exp = [parse_output(v) for v in expected_outputs(source_raw).values()]
    got = parse_output(output_raw)
    if isinstance(got, dict) and all(isinstance(p, dict) for p in exp):
        for col, kind in ((0, "grand_total"), (1, "grand_count")):
            if all(INT_RE.match(t[col]) for t in got.values()):
                sums = {sum(int(t[col]) for t in p.values()) for p in exp}
                if len(sums) == 1:
                    cands.append({"component": "OUT", "kind": kind, "expected": str(sums.pop()),
                                  "claimed": str(sum(int(t[col]) for t in got.values()))})
        for g in sorted(set(got).union(*[set(p) for p in exp])):
            cands.append({"component": "OUT", "kind": "extra_group", "group": g})
            cands.append({"component": "OUT", "kind": "missing_group", "group": g})
            for col, kind in ((0, "group_total"), (1, "group_count")):
                if g in got and all(g in p for p in exp):
                    vals = {p[g][col] for p in exp}
                    if len(vals) == 1:
                        cands.append({"component": "OUT", "kind": kind, "group": g,
                                      "claimed": got[g][col], "expected": vals.pop()})
    for w in cands:
        if witness_valid(w, source_raw, output_raw, report_raw)[0]:
            return w
    return None


def certificate_problem(v, source_raw, output_raw, report_raw, expected_checker=None):
    """Clause 9. None if the certificate is well formed, else the reason it is malformed.

    expected_checker = (name, sha256) from the frozen arm registry. Clause 9 says checker.sha256 is the
    registered entry file's hash, so any other value is malformed (Codex review Dec 9, finding 1). With
    expected_checker None only the form is checked; the scorer never calls it that way."""
    if not isinstance(v, dict):
        return "not_object"
    files, chk = v.get("files"), v.get("checker")
    if v.get("contract") != CONTRACT_ID:
        return "contract"
    if not isinstance(files, dict):
        return "files"
    for f, raw in (("source_sha256", source_raw), ("output_sha256", output_raw), ("report_sha256", report_raw)):
        if files.get(f) != sha256(raw):
            return "files." + f
    if not isinstance(chk, dict) or not isinstance(chk.get("name"), str) or not isinstance(chk.get("sha256"), str) \
            or HEX64_RE.match(chk["sha256"]) is None:
        return "checker"
    if expected_checker is not None and (chk["name"], chk["sha256"]) != tuple(expected_checker):
        return "checker_identity"
    return None


def certificate_valid(v, source_raw, output_raw, report_raw, expected_checker=None):
    return certificate_problem(v, source_raw, output_raw, report_raw, expected_checker) is None
