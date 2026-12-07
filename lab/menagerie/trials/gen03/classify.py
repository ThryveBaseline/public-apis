#!/usr/bin/env python3
"""GEN-03 fault classifier (DESIGN.md, "Fault classes"). Public. Its output
names planted behaviors, so before the reveal it lives only inside the
sealed key; SEAL.json carries its sha256.

    python3 classify.py --key key.json [--examples examples]

A single deviation is one change to one example record, drawn from the
library in single_deviations() below:
- one leaf set to a boundary value, wrong type or format variant;
- one stop element removed, duplicated or inserted;
- one optional member added or removed;
- one raw-byte change.

For each probe the reference and every variant run. A planted behavior
(variant, kind) is exposed by a probe when that variant disagrees with the
reference on it with that kind.

Families: a probe family is one operation with one value, e.g. ("platform",
0). It is positional when it is applied at each stop index (or pair of
indices).
  S  exposed by some non-positional family, or by some positional family
     at >= half of the probes in that family;
  P  exposed only by positional families, each at < half of its probes;
  I  exposed by no single deviation.
"""
import argparse
import json
import pathlib


def _fmt(m):
    return "%02d:%02d" % divmod(m, 60)


def _min(t):
    return int(t[:2]) * 60 + int(t[3:])


def single_deviations(doc):
    out = []

    def cp():
        return json.loads(json.dumps(doc))

    def emit(family, positional, d):
        out.append((family, positional, json.dumps(d, ensure_ascii=False).encode("utf-8")))

    top = {
        "service_id": ["", "ab1234", "AB123", "AB12345", "AB1234\n", " AB1234", "A11234",
                       "ZZ0000", 1234, None, True, ["AB1234"]],
        "operator": ["northline", "Coastal", "metro", "METRO ", " METRO", "METROX", "", None, 1,
                     ["METRO"], "NORTHLINE", "COASTAL", "METRO"],
        "service_date": ["2025-01-01", "2024-12-31", "2030-12-31", "2031-01-01", "2027-02-29",
                         "2028-02-29", "2026-13-01", "2026-00-10", "2026-04-31", "2026-1-01",
                         "20260101", "2026/01/01", None, 20260101],
        "capacity": [49, 50, 51, 100, 1199, 1200, 1201, 0, -1, True, 50.0, "100", None],
        "notes": ["", "x" * 200, "x" * 201, "é" * 200, "é" * 201, None, 5],
    }
    for k, vals in top.items():
        for v in vals:
            d = cp()
            d[k] = v
            emit(("set", k, repr(v)), False, d)
    cap = doc["capacity"]
    if "reserved" in doc:
        r = doc["reserved"]
        for v in (r - 1, r, r + 1):
            d = cp(); d["capacity"] = v; emit(("capacity-rel", v - r), False, d)
        for v in [-1, 0, 1, cap - 1, cap, cap + 1, cap + 2, 1200, 1201, True, 1.0, "5", None]:
            d = cp(); d["reserved"] = v; emit(("set", "reserved", repr(v)), False, d)
        d = cp(); del d["reserved"]; emit(("remove", "reserved"), False, d)
    else:
        for v in [0, 1, cap - 1, cap, cap + 1, -1, True]:
            d = cp(); d["reserved"] = v; emit(("add", "reserved", repr(v)), False, d)
    for k in ("notes", "cancelled"):
        if k in doc:
            d = cp(); del d[k]; emit(("remove", k), False, d)
    codes = [s["code"] for s in doc["stops"]]
    inner = codes[1:-1]
    if "cancelled" not in doc and inner:
        for v in ([inner[0]], [inner[-1]], [codes[0]], [codes[-1]], ["ZZZ"], [inner[0], inner[0]],
                  [], list(inner), "ABC", [1], None):
            d = cp(); d["cancelled"] = v; emit(("add", "cancelled", repr(v)), False, d)
    d = cp(); d["extra"] = 1; emit(("add", "extra"), False, d)
    for k in ("service_id", "operator", "service_date", "capacity", "stops"):
        d = cp(); del d[k]; emit(("remove", k), False, d)
    stops = doc["stops"]
    n = len(stops)
    for k in range(n):
        for i in range(n):
            if i != k:
                d = cp(); d["stops"][k]["code"] = codes[i]; emit(("code-from-other",), True, d)
        for v in ["abc", "AB", "ABCD", "A1C", "ÄBC", 1, None]:
            d = cp(); d["stops"][k]["code"] = v; emit(("code", repr(v)), True, d)
        for v in [0, 1, 12, 13, -1, True, 1.0, "3", None]:
            d = cp(); d["stops"][k]["platform"] = v; emit(("platform", repr(v)), True, d)
        for j in (k - 1, k + 1):
            if 0 <= j < n:
                d = cp(); d["stops"][k]["platform"] = stops[j]["platform"]
                emit(("platform-from-neighbour",), True, d)
        for leaf in ("arr", "dep"):
            t = stops[k][leaf]
            if t is not None:
                m = _min(t)
                for delta in (-60, -16, -15, -1, 1, 15, 16, 60):
                    if 0 <= m + delta <= 1439:
                        d = cp(); d["stops"][k][leaf] = _fmt(m + delta)
                        emit(("shift", leaf, delta), True, d)
                for v in ["00:00", "23:59", "24:00", "12:60", "9:00", "09:00:00", "0900", None, 900]:
                    d = cp(); d["stops"][k][leaf] = v; emit(("time", leaf, repr(v)), True, d)
            else:
                d = cp(); d["stops"][k][leaf] = "12:00"; emit(("fill", leaf), True, d)
        if 0 < k < n - 1:
            a, b = _min(stops[k]["arr"]), _min(stops[k]["dep"])
            for rel, (na, nb) in {"dep=arr+0": (a, a), "dep=arr+14": (a, a + 14),
                                  "dep=arr+15": (a, a + 15), "dep=arr+16": (a, a + 16),
                                  "arr=dep-16": (b - 16, b), "arr=dep+1": (b + 1, b)}.items():
                if 0 <= na <= 1439 and 0 <= nb <= 1439:
                    d = cp(); d["stops"][k]["arr"] = _fmt(na); d["stops"][k]["dep"] = _fmt(nb)
                    emit(("dwell", rel), True, d)
        if k > 0 and stops[k]["arr"] is not None and stops[k - 1]["dep"] is not None:
            p = _min(stops[k - 1]["dep"])
            for rel, v in (("arr=prev.dep", p), ("arr=prev.dep-1", p - 1)):
                if 0 <= v <= 1439:
                    d = cp(); d["stops"][k]["arr"] = _fmt(v); emit(("order", rel), True, d)
        d = cp(); d["stops"][k]["extra"] = 1; emit(("stop-extra",), True, d)
        for key in ("code", "arr", "dep", "platform"):
            d = cp(); del d["stops"][k][key]; emit(("stop-missing", key), True, d)
        d = cp(); del d["stops"][k]; emit(("remove-stop",), True, d)
        d = cp(); d["stops"].insert(k + 1, json.loads(json.dumps(stops[k]))); emit(("dup-stop",), True, d)
        if 0 <= k < n - 1:
            lo = _min(stops[k]["dep"])
            hi = _min(stops[k + 1]["arr"])
            if hi - lo >= 4:
                used = set(codes)
                new = next(c for c in ("QQA", "QQB", "QQC", "QQD") if c not in used)
                d = cp()
                d["stops"].insert(k + 1, {"code": new, "arr": _fmt(lo + 1), "dep": _fmt(lo + 2),
                                          "platform": 1})
                emit(("insert-stop",), True, d)
    for v in ([], [stops[0]]):
        d = cp(); d["stops"] = v; emit(("set", "stops", len(v)), False, d)
    raw = json.dumps(doc).encode("utf-8")
    out.append((("raw", "bom"), False, b"\xef\xbb\xbf" + raw))
    out.append((("raw", "trailing"), False, raw + b"x"))
    out.append((("raw", "dup-operator"), False, raw[:-1] + b', "operator": "METRO"}'))
    out.append((("raw", "nan-capacity"), False,
                raw.replace(b'"capacity": %d' % cap, b'"capacity": NaN', 1)))
    return out


def _load(src, name):
    ns = {"__name__": name}
    exec(compile(src, "<" + name + ">", "exec"), ns)
    return ns["verify"]


def _outcome(fn, raw):
    try:
        ok, _ = fn(raw)
    except Exception:
        return "CRASH"
    return "ACCEPT" if ok else "REJECT"


def _kind(o, v):
    if v == "CRASH":
        return "CRASH"
    if o == "REJECT" and v == "ACCEPT":
        return "ACCEPTS_INVALID"
    if o == "ACCEPT" and v == "REJECT":
        return "REJECTS_VALID"
    return None


def classify(key, examples):
    oracle = _load(key["oracle_source"], "oracle")
    fns = {v: _load(s, v) for v, s in key["variant_sources"].items()}
    planted = {(p["variant"], p["kind"]) for p in key["planted"]}
    fam_total, fam_hits, fam_pos = {}, {}, {}
    probes = 0
    for ex in examples:
        for family, positional, raw in single_deviations(ex):
            probes += 1
            fam_total[family] = fam_total.get(family, 0) + 1
            fam_pos[family] = positional
            o = _outcome(oracle, raw)
            for v, fn in fns.items():
                k = _kind(o, _outcome(fn, raw))
                if (v, k) in planted:
                    fam_hits.setdefault((v, k), {}).setdefault(family, 0)
                    fam_hits[(v, k)][family] += 1
    result = {}
    for v, k in sorted(planted):
        hits = fam_hits.get((v, k), {})
        if not hits:
            cls = "I"
        elif any(not fam_pos[f] or 2 * c >= fam_total[f] for f, c in hits.items()):
            cls = "S"
        else:
            cls = "P"
        result["%s/%s" % (v, k)] = {
            "class": cls,
            "exposing_families": {repr(f): [c, fam_total[f]] for f, c in sorted(hits.items(), key=repr)},
        }
    return {"probes": probes, "examples": len(examples), "classes": result}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", required=True)
    ap.add_argument("--examples", default=str(pathlib.Path(__file__).resolve().parent / "examples"))
    a = ap.parse_args()
    key = json.loads(pathlib.Path(a.key).read_bytes())
    exs = [json.loads(p.read_text()) for p in sorted(pathlib.Path(a.examples).glob("*.json"))]
    print(json.dumps(classify(key, exs), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
