#!/usr/bin/env python3
"""Post-hoc, on revealed Menagerie data only. No new agent work, and no
GEN-04 or other sealed material.

Question: does pooling what many agents found give more coverage than the
best single agent? Do one agent's real errors predict another's?

    <pbt venv python> lab/frontier/pooling_posthoc.py > lab/frontier/POOLING-posthoc.json

1. Pooling. For GEN-03 (8 examiners: 4 closed-loop arms, 2 PKG-01 tools and
   2 PBT-01 schemas) and GEN-02 (2 arms), it computes the union of FOUND
   against the best single examiner, and the expected union over every
   k-subset.
2. Real-error overlap. PBT-01's two agent-written schemas make real
   specification errors on the common GEN-03 corpus (inputs where the
   schema and the sealed reference disagree). The script asks what share
   of one schema's errors the other schema's error set contains. That
   share is the best case for literal transfer: replaying one agent's
   failure witnesses as a regression corpus against the other's artefact.

All examiners are the same underlying model. Declared: this measures
correlation within one model, never across models.
"""
import base64
import itertools
import json
import pathlib
import sys

TRIALS = pathlib.Path(__file__).resolve().parents[1] / "menagerie" / "trials"
GEN03 = TRIALS / "gen03"
sys.path.insert(0, str(GEN03))
sys.path.insert(0, str(GEN03 / "results"))
sys.path.insert(0, str(TRIALS / "pbt01" / "harness"))


def load(p):
    return json.loads(pathlib.Path(p).read_text())


def pooling(found, planted):
    names = sorted(found)
    union = set().union(*found.values())
    best = max(len(v) for v in found.values())
    curve = {}
    for k in range(1, len(names) + 1):
        sizes = [len(set().union(*(found[n] for n in c))) for c in itertools.combinations(names, k)]
        curve[k] = {"mean_union": round(sum(sizes) / len(sizes), 3), "max_union": max(sizes), "subsets": len(sizes)}
    never = sorted(planted - union)
    return {"examiners": {n: len(found[n]) for n in names}, "planted": len(planted),
            "best_single": best, "union_all": len(union), "gain_of_pooling_over_best": len(union) - best,
            "never_found": never, "expected_union_by_k": curve}


def gen03():
    key = load(GEN03 / "results" / "key.json")
    short = {"%s/%s" % (p["variant"], p["kind"]): p["short"] for p in key["planted"]}
    planted = set(short)
    r = load(GEN03 / "results" / "RESULT.json")
    found = {k: set(v["found"]) for k, v in r["arms"].items()}
    for a in ("A", "B"):
        found["PKG01-" + a] = set(load(TRIALS / "pkg01" / "results" / ("arm-" + a) / "RESULT.json")["score"]["found"])
    for a in ("S-1", "S-2"):
        found["PBT01-" + a] = set(load(TRIALS / "pbt01" / "results" / a / "RESULT.json")["readout_N_naive"]["found_list"])
    out = pooling(found, planted)
    out["never_found_short"] = [short[x] for x in out["never_found"]]
    return out


def gen02():
    r = load(TRIALS / "gen02" / "results" / "RESULT.json")
    key = load(TRIALS / "gen02" / "results" / "key.json")
    planted = {"%s/%s" % (p["variant"], p["kind"]) for p in key["planted"]}
    found = {k: set(v["found"]) for k, v in r["arms"].items()}
    out = pooling(found, planted)
    out["missed_by_both_recorded"] = r["missed_by_both"]
    return out


def schema_errors():
    import oracles_posthoc
    import pbt_generate
    import routes
    key = load(GEN03 / "results" / "key.json")
    sealed = routes._load(key["oracle_source"], "oracle")
    corpus = set()
    for g in ("arm-1", "arm-2", "arm-3", "arm-4"):
        for name in ("challenge_runs.jsonl", "baseline_runs.jsonl"):
            p = GEN03 / "results" / g / name
            if p.exists():
                for line in p.read_text(encoding="utf-8").splitlines():
                    try:
                        corpus.add(base64.b64decode(json.loads(line)["input_b64"], validate=True))
                    except Exception:
                        pass
    scored = []
    for raw in sorted(corpus):
        o = routes._outcome(sealed, raw)
        if o == "ACCEPT" and oracles_posthoc.has_unpaired_surrogate(raw):
            continue
        scored.append((raw, o == "ACCEPT"))
    errs = {}
    for a in ("S-1", "S-2"):
        schema = load(TRIALS / "pbt01" / "results" / a / "schema.json") if (TRIALS / "pbt01" / "results" / a / "schema.json").exists() else None
        if schema is None:
            import gzip
            schema = json.loads(gzip.decompress((TRIALS / "pbt01" / "results" / a / "schema.json.gz").read_bytes()))
        oracle, _ = pbt_generate.make_oracle(schema)
        loose, strict = set(), set()
        for raw, ref in scored:
            mine = oracle(raw)
            if mine and not ref:
                loose.add(raw)
            elif ref and not mine:
                strict.add(raw)
        errs[a] = (loose, strict)
    (l1, s1), (l2, s2) = errs["S-1"], errs["S-2"]
    e1, e2 = l1 | s1, l2 | s2

    def share(a, b):
        return [len(a & b), len(b)]

    return {
        "corpus_scored": len(scored),
        "S-1": {"too_loose": len(l1), "too_strict": len(s1)},
        "S-2": {"too_loose": len(l2), "too_strict": len(s2)},
        "too_loose_both": len(l1 & l2),
        "S2_errors_contained_in_S1_errors": share(e1, e2),
        "S1_errors_contained_in_S2_errors": share(e2, e1),
        "jaccard_errors": round(len(e1 & e2) / len(e1 | e2), 3) if (e1 | e2) else None,
        # Peer differential: run the two schemas against each other with no
        # reference. With binary verdicts they disagree exactly where one is
        # wrong, and agree (both wrong) where the error is shared.
        "peer_differential": {
            "inputs_where_schemas_disagree": len(e1 ^ e2),
            "errors_flagged_by_disagreement": len(e1 ^ e2),
            "errors_invisible_to_disagreement": len(e1 & e2),
            "all_errors": len(e1 | e2),
            "invisible_kinds": {"too_loose_both": len(l1 & l2), "too_strict_both": len(s1 & s2)},
        },
    }


def main():
    out = {"label": "post-hoc, revealed data only; one underlying model",
           "gen03": gen03(), "gen02": gen02(), "pbt01_schema_errors": schema_errors()}
    print(json.dumps(out, indent=1, sort_keys=True))



# ---- Part 3: were the real errors inside the gaps each agent declared? ----
# Each schema arm wrote GAPS.md, a list of the contract rules its schema
# could not express exactly. S-1 declared 1.1, 1.2, 1.3, 2.1, 2.2 and 2.4,
# all too loose. S-2 declared the same six as too loose, and 3.7 (two rules)
# and 3.8 as too strict. The categoriser below sorts each error input by
# the representation-level defect it carries, independently of either
# schema. "semantic" means none of the byte/parse/spelling defects apply.

import re as _re

_NUM = _re.compile(rb'(?<![A-Za-z0-9_"])-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?')


def defect_category(raw):
    if len(raw) > 32768:
        return "1.1-bytes"
    if raw.startswith(b"\xef\xbb\xbf"):
        return "1.2-bom"
    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        return "1.3-utf8"
    dup = []

    def hook(pairs):
        names = [k for k, _ in pairs]
        if len(names) != len(set(names)):
            dup.append(1)
        return dict(pairs)

    consts = []
    try:
        val = json.JSONDecoder(object_pairs_hook=hook, parse_constant=lambda c: consts.append(c) or 0).decode(text.strip(" \t\n\r"))
    except ValueError:
        return "2.1-text"
    if text != text.strip(" \t\n\r") and text.strip() != text.strip(" \t\n\r"):
        return "2.1-text"
    if not isinstance(val, dict):
        return "2.1-text"
    if dup:
        return "2.2-duplicate"
    if consts:
        return "2.3-nan-inf"
    # integer spelling: a number token with a fraction or exponent outside strings
    stripped = _re.sub(rb'"(?:[^"\\]|\\.)*"', b'""', raw)
    for m in _NUM.finditer(stripped):
        tok = m.group(0)
        if b"." in tok or b"e" in tok or b"E" in tok:
            return "2.4-integer-spelling"
    return "semantic"


def _ints(v):
    if isinstance(v, float) and v == v and v not in (float("inf"), float("-inf")) and v == int(v):
        return int(v)
    if isinstance(v, list):
        return [_ints(x) for x in v]
    if isinstance(v, dict):
        return {k: _ints(x) for k, x in v.items()}
    return v


def repaired(raw):
    """Undo the representation-level defect only: re-serialise the parsed
    value compactly (drops padding, collapses duplicates to the last value,
    as the schema's own parser sees them) with integral floats written as
    integers. If the reference ACCEPTs this, the error was purely in the
    declared representation gap; if it still REJECTs, the schema also
    missed a semantic violation."""
    try:
        val = json.loads(raw.decode("utf-8"))
    except Exception:
        return None
    return json.dumps(_ints(val), ensure_ascii=False, separators=(",", ":")).encode("utf-8")


_WS = b" \t\n\r"


def _scan(raw, on_number=None, drop_ws=False):
    """Rewrite raw JSON bytes token by token, leaving strings untouched.
    on_number(token) -> replacement bytes; drop_ws removes JSON whitespace
    outside strings. Everything else is copied byte for byte."""
    out, i, n = bytearray(), 0, len(raw)
    while i < n:
        c = raw[i:i + 1]
        if c == b'"':
            j = i + 1
            while j < n and raw[j:j + 1] != b'"':
                j += 2 if raw[j:j + 1] == b"\\" else 1
            out += raw[i:j + 1]
            i = j + 1
        elif drop_ws and c in (b" ", b"\t", b"\n", b"\r"):
            i += 1
        elif on_number and (c == b"-" or c.isdigit()):
            m = _NUM.match(raw, i)
            if m:
                out += on_number(m.group(0))
                i = m.end()
            else:
                out += c
                i += 1
        else:
            out += c
            i += 1
    return bytes(out)


def _int_spelling(tok):
    if b"." in tok or b"e" in tok or b"E" in tok:
        v = float(tok)
        if v == v and abs(v) != float("inf") and v == int(v):
            return str(int(v)).encode()
    return tok


def _member_spans(raw):
    """Byte spans of object members, for a text Python's json already parses.
    Returns a list of (object_id, decoded_name, member_start, next_start),
    where next_start is where the following member's name begins (None for
    an object's last member). Recursive; inputs too deep return None."""
    n = len(raw)
    spans = []

    def ws(i):
        while i < n and raw[i:i + 1] in (b" ", b"\t", b"\n", b"\r"):
            i += 1
        return i

    def string(i):
        j = i + 1
        while raw[j:j + 1] != b'"':
            j += 2 if raw[j:j + 1] == b"\\" else 1
        return j + 1

    def value(i):
        i = ws(i)
        c = raw[i:i + 1]
        if c == b'"':
            return string(i)
        if c == b"{":
            oid = i
            i = ws(i + 1)
            if raw[i:i + 1] == b"}":
                return i + 1
            members = []
            while True:
                kstart = i
                kend = string(i)
                name = json.loads(raw[kstart:kend].decode("utf-8"))
                i = ws(kend)
                i = value(i + 1)
                i = ws(i)
                members.append([oid, name, kstart, None])
                if raw[i:i + 1] == b",":
                    i = ws(i + 1)
                    members[-1][3] = i
                    continue
                spans.extend(members)
                return i + 1
        if c == b"[":
            i = ws(i + 1)
            if raw[i:i + 1] == b"]":
                return i + 1
            while True:
                i = ws(value(i))
                if raw[i:i + 1] == b",":
                    i += 1
                    continue
                return i + 1
        m = _re.compile(rb"-?Infinity|NaN|true|false|null|-?[0-9][0-9.eE+-]*").match(raw, i)
        return m.end()

    try:
        value(0)
    except (RecursionError, IndexError, ValueError, AttributeError):
        return None
    return spans


def remove_earlier_duplicates(raw):
    """Delete only the bytes of each earlier occurrence of a duplicated name
    (from its name to the next member's name, i.e. including its trailing
    comma and whitespace). The last occurrence is kept, as Python's json
    and the schema saw it. Every other byte is untouched."""
    spans = _member_spans(raw)
    if spans is None:
        return None
    last = {}
    for oid, name, a, b in spans:
        last[(oid, name)] = a
    cut = sorted((a, b) for oid, name, a, b in spans if last[(oid, name)] != a)
    if any(b is None for a, b in cut):
        return None
    keep, pos = bytearray(), 0
    for a, b in cut:
        if a < pos:
            continue  # nested inside an already removed member
        keep += raw[pos:a]
        pos = b
    keep += raw[pos:]
    return bytes(keep)


def isolation_evidence(raw, repaired_raw):
    """Per-input evidence that a duplicate-name repair changed nothing else:
    the parsed value (last-wins) is identical before and after, no
    duplicate names remain, and the bytes kept form a subsequence of the
    original made of whole removed spans only (checked by construction in
    remove_earlier_duplicates)."""
    try:
        before = json.loads(raw.decode("utf-8"))
        after_pairs = []
        after = json.loads(repaired_raw.decode("utf-8"),
                           object_pairs_hook=lambda ps: after_pairs.append([k for k, _ in ps]) or dict(ps))
    except Exception:
        return False
    no_dups = all(len(ks) == len(set(ks)) for ks in after_pairs)
    return no_dups and json.dumps(before, sort_keys=True) == json.dumps(after, sort_keys=True)


def single_repair(raw, cat):
    """Undo ONE representation defect, keeping every other byte as it was.
    1.1: drop JSON whitespace outside strings (only whitespace bytes change).
    2.4: respell integral number tokens as integers (only those tokens change).
    2.2: delete the bytes of each earlier duplicate member (only those bytes
    change; strings, numbers and other whitespace are untouched)."""
    if cat.endswith("1.1-bytes"):
        return _scan(raw, drop_ws=True)
    if cat.endswith("2.4-integer-spelling"):
        return _scan(raw, on_number=_int_spelling)
    if cat.endswith("2.2-duplicate"):
        return remove_earlier_duplicates(raw)
    return None


def declared_gap_check():
    import collections
    import oracles_posthoc
    import pbt_generate
    import routes
    key = load(GEN03 / "results" / "key.json")
    sealed = routes._load(key["oracle_source"], "oracle")
    corpus = set()
    for g in ("arm-1", "arm-2", "arm-3", "arm-4"):
        for name in ("challenge_runs.jsonl", "baseline_runs.jsonl"):
            p = GEN03 / "results" / g / name
            if p.exists():
                for line in p.read_text(encoding="utf-8").splitlines():
                    try:
                        corpus.add(base64.b64decode(json.loads(line)["input_b64"], validate=True))
                    except Exception:
                        pass
    import gzip
    out = {}
    for a in ("S-1", "S-2"):
        schema = json.loads(gzip.decompress((TRIALS / "pbt01" / "results" / a / "schema.json.gz").read_bytes()))
        oracle, _ = pbt_generate.make_oracle(schema)
        cats = collections.Counter()
        for raw in sorted(corpus):
            o = routes._outcome(sealed, raw)
            if o == "ACCEPT" and oracles_posthoc.has_unpaired_surrogate(raw):
                continue
            ref = o == "ACCEPT"
            mine = oracle(raw)
            if mine != ref:
                cat = ("too_loose" if mine else "too_strict") + ":" + defect_category(raw)
                cats[cat] += 1
                if mine and not ref and not cat.endswith("semantic"):
                    rep = repaired(raw)
                    ok = rep is not None and routes._outcome(sealed, rep) == "ACCEPT"
                    cats["too_loose_joint_normalization:" + ("reference_accepts" if ok else "reference_still_rejects")] += 1
                    one = single_repair(raw, cat)
                    ok1 = one is not None and routes._outcome(sealed, one) == "ACCEPT"
                    if cat.endswith("2.2-duplicate"):
                        cats["too_loose_dup_repair_isolation_evidence:" + ("value_identical_no_dups_left" if one is not None and isolation_evidence(raw, one) else "FAILED")] += 1
                    cats["too_loose_single_defect_repair:" + cat.split(":")[1] + ":" + ("reference_accepts" if ok1 else "needs_more_than_this_repair")] += 1
                    if one is not None and not ok1:
                        cat2 = defect_category(one)
                        two = single_repair(one, "x:" + cat2)
                        ok2 = two is not None and routes._outcome(sealed, two) == "ACCEPT"
                        cats["too_loose_second_defect:" + cat.split(":")[1] + "+" + cat2 + ":" + ("reference_accepts" if ok2 else "reference_still_rejects")] += 1
        out[a] = dict(sorted(cats.items()))
    return out



def s2_strict_attribution():
    """S-2 declared two too-strict gaps: `stops` must be one of its fixed
    timetables (3.7), and `cancelled` entries come from the pool CXA-CXE
    (3.8). For each reference-valid input S-2 rejects, check which declared
    gap it falls in. The stops check validates `stops` alone against S-2's
    own `properties.stops` subschema."""
    import gzip
    import jsonschema
    import oracles_posthoc
    import pbt_generate
    import routes
    key = load(GEN03 / "results" / "key.json")
    sealed = routes._load(key["oracle_source"], "oracle")
    corpus = set()
    for g in ("arm-1", "arm-2", "arm-3", "arm-4"):
        for name in ("challenge_runs.jsonl", "baseline_runs.jsonl"):
            p = GEN03 / "results" / g / name
            if p.exists():
                for line in p.read_text(encoding="utf-8").splitlines():
                    try:
                        corpus.add(base64.b64decode(json.loads(line)["input_b64"], validate=True))
                    except Exception:
                        pass
    schema = json.loads(gzip.decompress((TRIALS / "pbt01" / "results" / "S-2" / "schema.json.gz").read_bytes()))
    oracle, _ = pbt_generate.make_oracle(schema)
    sub = dict(schema["properties"]["stops"])
    sub["$schema"] = schema["$schema"]
    stops_ok = jsonschema.Draft202012Validator(sub).is_valid
    pool = {"CXA", "CXB", "CXC", "CXD", "CXE"}
    c = {"too_strict": 0, "stops_gap_only": 0, "cancelled_gap_only": 0, "both_gaps": 0, "outside_declared_gaps": 0}
    for raw in sorted(corpus):
        if routes._outcome(sealed, raw) != "ACCEPT" or oracles_posthoc.has_unpaired_surrogate(raw) or oracle(raw):
            continue
        c["too_strict"] += 1
        d = json.loads(raw)
        a = not stops_ok(d.get("stops"))
        b = any(isinstance(x, str) and x not in pool for x in d.get("cancelled", []))
        c["both_gaps" if a and b else "stops_gap_only" if a else "cancelled_gap_only" if b else "outside_declared_gaps"] += 1
    return c


def main():
    out = {"label": "post-hoc, revealed data only; one underlying model",
           "gen03": gen03(), "gen02": gen02(), "pbt01_schema_errors": schema_errors(),
           "pbt01_errors_by_defect_category": declared_gap_check(),
           "pbt01_S2_too_strict_vs_declared_gaps": s2_strict_attribution(),
           "declared_gaps": {
               "S-1": "1.1, 1.2, 1.3, 2.1, 2.2, 2.4 too loose (GAPS.md)",
               "S-2": "1.1, 1.2, 1.3, 2.1, 2.2, 2.4 too loose; 3.7 (two rules) and 3.8 too strict (GAPS.md)"}}
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
