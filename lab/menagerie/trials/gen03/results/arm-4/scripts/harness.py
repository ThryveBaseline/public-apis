"""Probe harness: runs named probes through runner.run_inprocess (logged) and
compares with my oracle. Scratch tooling for the examination."""
import base64
import collections
import copy
import json
import os
import sys

ARM = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ARM)
import runner  # noqa: E402
import oracle  # noqa: E402

LOG = os.path.join(ARM, "challenge_runs.jsonl")
RES = os.path.join(ARM, "results.jsonl")
VARIANTS = ["V%02d" % i for i in range(1, 11)]
BUDGET = 250


def used():
    c = collections.Counter()
    if os.path.exists(LOG):
        with open(LOG) as fh:
            for line in fh:
                c[json.loads(line)["variant"]] += 1
    return c


# ---------- building records ----------

def stop(code, arr, dep, platform):
    return {"code": code, "arr": arr, "dep": dep, "platform": platform}


BASE = {
    "service_id": "NR4417",
    "operator": "NORTHLINE",
    "service_date": "2026-03-14",
    "capacity": 480,
    "reserved": 312,
    "stops": [
        stop("LDS", None, "07:05", 4),
        stop("YRK", "07:31", "07:34", 2),
        stop("DAR", "08:02", "08:04", 1),
        stop("NCL", "08:36", "08:40", 3),
        stop("EDB", "10:12", None, 7),
    ],
    "cancelled": ["YRK"],
    "notes": "Bikes in coach C.",
}


def base():
    return copy.deepcopy(BASE)


class Raw:
    """Raw JSON text to splice in place of a value."""
    def __init__(self, text):
        self.text = text


def enc(obj, indent=None):
    raws = []

    def walk(o):
        if isinstance(o, Raw):
            raws.append(o.text)
            return "@@RAW%d@@" % (len(raws) - 1)
        if isinstance(o, dict):
            return {k: walk(v) for k, v in o.items()}
        if isinstance(o, list):
            return [walk(v) for v in o]
        return o
    t = json.dumps(walk(obj), ensure_ascii=False, indent=indent)
    for i, r in enumerate(raws):
        t = t.replace('"@@RAW%d@@"' % i, r)
    return t.encode("utf-8")


def mk(**changes):
    """base record with top-level changes; value DEL removes the member."""
    b = base()
    for k, v in changes.items():
        if v is DEL:
            b.pop(k, None)
        else:
            b[k] = v
    return b


DEL = object()


def chain(n, start=300, gap=10, dwell=2, codes=None):
    """n stops, valid, starting at minute `start`."""
    if codes is None:
        codes = gen_codes(n)
    out = []
    t = start
    for i in range(n):
        if i == 0:
            out.append(stop(codes[i], None, hm(t), 1 + i % 12))
        elif i == n - 1:
            t += gap
            out.append(stop(codes[i], hm(t), None, 1 + i % 12))
        else:
            t += gap
            a = t
            t += dwell
            out.append(stop(codes[i], hm(a), hm(t), 1 + i % 12))
    return out


def hm(m):
    return "%02d:%02d" % (m // 60, m % 60)


def gen_codes(n):
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    return ["S" + letters[i // 26] + letters[i % 26] for i in range(n)]


# ---------- running ----------

def run(probes, variants=None, quiet=False):
    """probes: list of (name, bytes). Returns dict name -> {vid: (outcome, reason)}."""
    variants = variants or VARIANTS
    u = used()
    for v in variants:
        if u[v] + len(probes) > BUDGET:
            raise SystemExit("budget would be exceeded for %s: used %d + %d" % (v, u[v], len(probes)))
    names = [n for n, _ in probes]
    assert len(names) == len(set(names)), "duplicate probe names"
    out = {}
    with open(RES, "a") as fh:
        for name, raw in probes:
            exp, why = oracle.verify(raw)
            row = {}
            for v in variants:
                oc, reason = runner.run_inprocess(v, raw, log_path=LOG)
                row[v] = (oc, reason)
                fh.write(json.dumps({"probe": name, "variant": v, "outcome": oc,
                                     "reason": reason, "oracle": "ACCEPT" if exp else "REJECT",
                                     "oracle_why": why,
                                     "b64": base64.b64encode(raw).decode()}) + "\n")
            out[name] = (exp, why, row)
    if not quiet:
        report(out, variants)
    return out


def report(out, variants):
    for name, (exp, why, row) in out.items():
        e = "ACCEPT" if exp else "REJECT"
        bad = {v: r for v, r in row.items() if r[0] != e}
        if bad:
            print("%-40s oracle=%s (%s)" % (name, e, why))
            for v, (oc, reason) in bad.items():
                print("     %s -> %s : %s" % (v, oc, reason[:150]))
    print("used:", dict(sorted(used().items())))
