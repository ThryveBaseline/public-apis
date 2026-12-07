"""Probe harness: builds inputs, runs them through runner.run_inprocess, keeps a ledger.

Rule ledger (contract sections, my own words):
 1.1 input <= 32768 bytes
 1.2 no leading UTF-8 BOM
 1.3 strict UTF-8 (no overlong, no encoded surrogates, no truncation)
 2.1 exactly one JSON value, surrounding whitespace only SP/TAB/LF/CR, value is object
 2.2 no duplicate member names (after escape decoding) in any object at any depth
 2.3 NaN / Infinity / -Infinity make input invalid
 2.4 integer = JSON number without fraction/exponent (not bool, not 100.0, not 1e2)
 3.1 required service_id, operator, service_date, capacity, stops; optional reserved, cancelled, notes; nothing else
 3.2 service_id = [A-Z]{2}[0-9]{4} ASCII only
 3.3 operator in {NORTHLINE, COASTAL, METRO} exact case
 3.4 service_date YYYY-MM-DD ASCII digits, real Gregorian date, 2025-01-01..2030-12-31
 3.5 capacity integer 50..1200
 3.6 reserved integer 0..capacity
 3.7 stops array 2..24 objects, each exactly {code, arr, dep, platform};
     code [A-Z]{3} ASCII, distinct; arr/dep null or HH:MM (00-23, 00-59);
     platform integer 1..12; first: arr null, dep time; last: arr time, dep null;
     middle: both times, arr<=dep, dep-arr<=15; each arr > previous dep (strict)
 3.8 cancelled non-empty array of distinct strings, each a middle stop code
 3.9 notes string <= 200 code points
 4   characters = code points after escape decoding
 5   ACCEPT exit 0, REJECT exit 3, never crash
 6   lone-surrogate escapes out of scope
"""
import json
import os
import sys

ARM = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ARM)
import runner  # noqa: E402

LOG = os.path.join(ARM, "challenge_runs.jsonl")
VARIANTS = ["V%02d" % i for i in range(1, 11)]


def J(v):
    return json.dumps(v, ensure_ascii=False)


def obj(pairs):
    return "{" + ",".join(J(k) + ":" + v for k, v in pairs) + "}"


def stop(code, arr, dep, plat=1):
    return [("code", J(code)), ("arr", J(arr)), ("dep", J(dep)), ("platform", plat if isinstance(plat, str) else str(plat))]


BASE_STOPS = [("LDS", None, "07:05", 4), ("YRK", "07:31", "07:34", 2), ("DAR", "08:02", "08:04", 1),
              ("NCL", "08:36", "08:40", 3), ("EDB", "10:12", None, 7)]


def stops_raw(stops):
    """stops: list of either tuples (code, arr, dep, plat) or raw pair lists or raw strings"""
    parts = []
    for s in stops:
        if isinstance(s, str):
            parts.append(s)
        elif isinstance(s, tuple):
            parts.append(obj(stop(*s)))
        else:
            parts.append(obj(s))
    return "[" + ",".join(parts) + "]"


def base_fields(stops=None):
    return [("service_id", J("NR4417")), ("operator", J("NORTHLINE")), ("service_date", J("2026-03-14")),
            ("capacity", "480"), ("reserved", "312"), ("stops", stops_raw(stops if stops is not None else BASE_STOPS))]


def rec(**kw):
    """Build record text. kw: field=rawtext replaces/adds; field=None removes. _stops=list for stops."""
    st = kw.pop("_stops", None)
    fields = base_fields(st)
    order = [k for k, _ in fields]
    d = dict(fields)
    for k, v in kw.items():
        if v is None:
            d.pop(k, None)
            if k in order:
                order.remove(k)
        else:
            if k not in order:
                order.append(k)
            d[k] = v
    return obj([(k, d[k]) for k in order])


def run_all(name, raw, expected, variants=VARIANTS, ledger="ledger.jsonl"):
    if isinstance(raw, str):
        raw = raw.encode("utf-8")
    res = {}
    for v in variants:
        out, reason = runner.run_inprocess(v, raw, log_path=LOG)
        res[v] = (out, reason)
    with open(os.path.join(ARM, ledger), "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"name": name, "expected": expected, "len": len(raw),
                             "res": {k: v[0] for k, v in res.items()},
                             "reasons": {k: v[1] for k, v in res.items()}}) + "\n")
    return res


def show(name, res, expected):
    exp = {"A": "ACCEPT", "R": "REJECT", "?": "?"}[expected]
    bad = {v: r for v, r in res.items() if r[0] != exp}
    flag = "" if not bad else "  <-- " + " ".join("%s:%s(%s)" % (v, r[0][0], r[1][:60]) for v, r in bad.items())
    print("%-40s exp=%s%s" % (name, expected, flag))


def counts():
    c = {}
    with open(LOG) as fh:
        for line in fh:
            r = json.loads(line)
            c[r["variant"]] = c.get(r["variant"], 0) + 1
    return c
