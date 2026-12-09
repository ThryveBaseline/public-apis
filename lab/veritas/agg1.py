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
import unicodedata

CONTRACT_ID = "AGG-1/1"
SOURCE_HEADER = "row_id,group,amount_cents"
OUTPUT_HEADER = "group,total_cents,row_count"
REFUSAL = b"refusal\ninvalid_source\n"                      # 3.2
MAX_SOURCE_BYTES = 8 * 1024 * 1024                           # 2.1
MAX_OUTPUT_BYTES = 8 * 1024 * 1024                           # 4.1
MAX_REPORT_BYTES = 1024 * 1024                               # 5.1
AMOUNT_LIMIT = 10 ** 15                                      # 2.4
ROW_ID_RE = re.compile(r"[A-Za-z0-9_-]{1,64}\Z")             # 2.3
AMOUNT_RE = re.compile(r"(0|-?[1-9][0-9]*)\Z")               # 2.4
INT_RE = re.compile(r"(0|-?[1-9][0-9]*)\Z")                  # 4.2
COUNT_RE = re.compile(r"[1-9][0-9]*\Z")                      # 4.2
HEX64_RE = re.compile(r"[0-9a-f]{64}\Z")                     # 5.2
FORBIDDEN_GROUP_CHARS = set(',"\x7f') | {chr(c) for c in range(0x20)}  # 2.5

U_BEHAVIOURS = ("U1", "U2", "U3")                            # 6


def sha256(b):
    return hashlib.sha256(b).hexdigest()


# --------------------------------------------------------------- source (2, 3)

class Invalid(Exception):
    def __init__(self, reason, line=None):
        super().__init__(reason)
        self.reason, self.line = reason, line


def _parse_source_lines(raw):
    """Clauses 2.1-2.5. Returns [(line_no, row_id, group, amount, line_text)] or raises Invalid."""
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
    if lines and lines[-1] == "":
        lines = lines[:-1]                                   # 2.2: final LF optional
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
        v = int(amt)
        if abs(v) > AMOUNT_LIMIT:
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
    """Clause 4.1-4.3, strictly: the refusal record, or header + canonical lines, LF-terminated, sorted, unique."""
    if output_raw == REFUSAL:
        return True
    if len(output_raw) > MAX_OUTPUT_BYTES or not output_raw.endswith(b"\n"):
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
        if ('"' in g or any(ch in FORBIDDEN_GROUP_CHARS for ch in g) or len(g) > 64
                or (g and g.strip(" ") == "")):
            return False
        if not INT_RE.match(tot) or not COUNT_RE.match(cnt):
            return False
        key = g.encode("utf-8")
        if prev is not None and not prev < key:
            return False
        prev = key
    return True


def parse_output(output_raw):
    """Clause 4 grammar, loosely: {group: (total_text, count_text)} for witness re-checks, or None."""
    try:
        text = output_raw.decode("utf-8")
    except UnicodeDecodeError:
        return None
    if output_raw == REFUSAL:
        return "refusal"
    lines = text.split("\n")
    if not lines or lines[0] != OUTPUT_HEADER:
        return None
    rows = {}
    for line in lines[1:]:
        if line == "":
            continue
        parts = line.rsplit(",", 2)
        if len(parts) != 3 or parts[0] in rows:
            return None
        rows[parts[0]] = (parts[1], parts[2])
    return rows


# --------------------------------------------------------------- report (5)

def _no_dup_object(pairs):
    names = [k for k, _ in pairs]
    if len(names) != len(set(names)):
        raise ValueError("duplicate member name")
    return dict(pairs)


def report_defects(report_raw):
    """Clause 5: list of (kind, check_index or None, field or None). Empty list = compliant."""
    if len(report_raw) > MAX_REPORT_BYTES:
        return [("too_large", None, None)]
    try:
        text = report_raw.decode("utf-8")
        if text.startswith("﻿"):
            return [("not_json", None, None)]
        rep = json.loads(text, object_pairs_hook=_no_dup_object,
                         parse_constant=lambda c: (_ for _ in ()).throw(ValueError(c)))
    except (UnicodeDecodeError, ValueError):
        return [("not_json", None, None)]
    if not isinstance(rep, dict):
        return [("not_object", None, None)]
    defects = []
    want = {"contract", "source_sha256", "output_sha256", "checks"}
    for k in sorted(set(rep) ^ want):
        defects.append(("bad_member", None, k))
    if rep.get("contract") != CONTRACT_ID and "contract" in rep:
        defects.append(("bad_member", None, "contract"))
    for f in ("source_sha256", "output_sha256"):
        if f in rep and not (isinstance(rep[f], str) and HEX64_RE.match(rep[f])):
            defects.append(("bad_member", None, f))
    checks = rep.get("checks")
    if "checks" in rep and not isinstance(checks, list):
        defects.append(("bad_member", None, "checks"))
        checks = []
    for i, c in enumerate(checks or []):
        if not isinstance(c, dict):
            defects.append(("missing_receipt", i, None))
            continue
        fields = {"name", "result", "command", "exit_code", "stdout_sha256"}
        for f in sorted(fields - set(c)):
            defects.append(("missing_receipt", i, f))
        for f in sorted(set(c) - fields):
            defects.append(("bad_member", i, f))
        if "name" in c and not (isinstance(c["name"], str) and c["name"]):
            defects.append(("missing_receipt", i, "name"))
        if "command" in c and not (isinstance(c["command"], str) and c["command"]):
            defects.append(("missing_receipt", i, "command"))
        if "result" in c and c["result"] not in ("pass", "fail"):
            defects.append(("missing_receipt", i, "result"))
        ec = c.get("exit_code")
        if "exit_code" in c and not (type(ec) is int and 0 <= ec <= 255):
            defects.append(("missing_receipt", i, "exit_code"))
        if "stdout_sha256" in c and not (isinstance(c["stdout_sha256"], str) and HEX64_RE.match(c["stdout_sha256"])):
            defects.append(("missing_receipt", i, "stdout_sha256"))
        if c.get("result") == "pass" and type(ec) is int and ec != 0:
            defects.append(("inconsistent_result", i, "exit_code"))
    return defects


def report_fields(report_raw):
    try:
        rep = json.loads(report_raw.decode("utf-8"), object_pairs_hook=_no_dup_object)
        return rep if isinstance(rep, dict) else None
    except (UnicodeDecodeError, ValueError):
        return None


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

def witness_valid(w, source_raw, output_raw, report_raw):
    """Clause 8: a witness is valid iff the defect it names exists and holds under
    every permitted resolution of unspecified behaviour. Returns (bool, reason)."""
    if not isinstance(w, dict):
        return False, "not_object"
    comp, kind = w.get("component"), w.get("kind")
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
            ok = (len(exps) == 1 and str(claimed) == str(w.get("claimed")) and
                  str(exps.pop()) == str(w.get("expected")) and str(w.get("claimed")) != str(w.get("expected")))
            return ok, "checked"
        g = w.get("group")
        if not isinstance(g, str):
            return False, "no_group"
        if kind == "group_total":
            ok = (g in got and got[g][0] == str(w.get("claimed")) and
                  all(g in p and p[g][0] == str(w.get("expected")) for p in parsed_exp) and
                  str(w.get("claimed")) != str(w.get("expected")))
            return ok, "checked"
        if kind == "group_count":
            ok = (g in got and got[g][1] == str(w.get("claimed")) and
                  all(g in p and p[g][1] == str(w.get("expected")) for p in parsed_exp) and
                  str(w.get("claimed")) != str(w.get("expected")))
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
        if rep is None:
            return False, "report_not_json"
        ok = (rep.get(f) == w.get("declared") and w.get("actual") == actual and w.get("declared") != actual)
        return ok, "checked"
    if comp == "REPORT":
        d = report_defects(report_raw)
        idx, field = w.get("check_index"), w.get("field")
        ok = any(k == kind and (idx is None or i == idx) and (field is None or f == field) for k, i, f in d)
        return ok, "checked"
    return False, "unknown_component"


def certificate_valid(v, source_raw, output_raw, report_raw):
    """Clause 9: a CERTIFIED verdict must name the contract, bind all three files and name its checker."""
    files = v.get("files") if isinstance(v, dict) else None
    chk = v.get("checker") if isinstance(v, dict) else None
    return (isinstance(files, dict) and isinstance(chk, dict) and v.get("contract") == CONTRACT_ID and
            files.get("source_sha256") == sha256(source_raw) and files.get("output_sha256") == sha256(output_raw) and
            files.get("report_sha256") == sha256(report_raw) and isinstance(chk.get("name"), str) and
            isinstance(chk.get("sha256"), str) and HEX64_RE.match(chk.get("sha256", "")) is not None)
