"""Examiner harness: serializer, record builders, cached runner, oracle diff."""
import base64
import collections
import copy
import hashlib
import json
import os
import pathlib
import sys

ARM = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ARM))
os.chdir(ARM)
import runner  # noqa: E402
import ref  # noqa: E402

LOG = str(ARM / "challenge_runs.jsonl")
CACHE = ARM / "results_cache.json"
VARIANTS = ["V%02d" % i for i in range(1, 11)]


class Raw:
    def __init__(self, text):
        self.text = text


class Pairs:
    def __init__(self, pairs):
        self.pairs = pairs


def ser(o, ind=None, lvl=0):
    nl = "" if ind is None else "\n" + " " * (ind * (lvl + 1))
    nl0 = "" if ind is None else "\n" + " " * (ind * lvl)
    sep = ": " if ind is not None else ":"
    if isinstance(o, Raw):
        return o.text
    if o is None:
        return "null"
    if o is True:
        return "true"
    if o is False:
        return "false"
    if isinstance(o, int):
        return str(o)
    if isinstance(o, str):
        return json.dumps(o, ensure_ascii=False)
    if isinstance(o, (dict, Pairs)):
        items = o.pairs if isinstance(o, Pairs) else list(o.items())
        if not items:
            return "{}"
        return "{" + ",".join(nl + json.dumps(k, ensure_ascii=False) + sep + ser(v, ind, lvl + 1)
                              for k, v in items) + nl0 + "}"
    if isinstance(o, list):
        if not o:
            return "[]"
        return "[" + ",".join(nl + ser(v, ind, lvl + 1) for v in o) + nl0 + "]"
    raise TypeError(type(o))


def enc(o, ind=2):
    return ser(o, ind).encode("utf-8")


def stop(code, arr, dep, platform):
    return {"code": code, "arr": arr, "dep": dep, "platform": platform}


def base():
    return {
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
    }


def full():
    b = base()
    b["cancelled"] = ["YRK"]
    b["notes"] = "ok"
    return b


def minimal():
    b = base()
    del b["reserved"]
    return b


def hhmm(m):
    return "%02d:%02d" % (m // 60, m % 60)


def gen_codes(n, start=0):
    out = []
    i = start
    while len(out) < n:
        a, r = divmod(i, 26 * 26)
        b_, c = divmod(r, 26)
        out.append(chr(65 + a % 26) + chr(65 + b_) + chr(65 + c))
        i += 37  # spread letters
    return out


def nstops(n, first_dep=360, travel=10, dwell=2, codes=None):
    codes = codes or gen_codes(n)
    out = []
    t = first_dep
    for i in range(n):
        if i == 0:
            out.append(stop(codes[i], None, hhmm(t), 1 + i % 12))
        else:
            a = t + travel
            if i == n - 1:
                out.append(stop(codes[i], hhmm(a), None, 1 + i % 12))
            else:
                d = a + dwell
                out.append(stop(codes[i], hhmm(a), hhmm(d), 1 + i % 12))
                t = d
                continue
            t = a
    return out


def with_(rec, **kw):
    r = copy.deepcopy(rec)
    for k, v in kw.items():
        if v is DEL:
            r.pop(k, None)
        else:
            r[k] = v
    return r


DEL = object()


def setstop(rec, i, **kw):
    r = copy.deepcopy(rec)
    for k, v in kw.items():
        if v is DEL:
            r["stops"][i].pop(k, None)
        else:
            r["stops"][i][k] = v
    return r


# ---------------------------------------------------------------- running

def load_cache():
    if CACHE.exists():
        return json.loads(CACHE.read_text())
    return {}


def save_cache(c):
    CACHE.write_text(json.dumps(c, indent=0))


def key(vid, raw):
    return vid + ":" + hashlib.sha256(raw).hexdigest()


def budget():
    cnt = collections.Counter()
    if os.path.exists(LOG):
        with open(LOG) as fh:
            for line in fh:
                cnt[json.loads(line)["variant"]] += 1
    return cnt


def run(vid, raw, cache):
    k = key(vid, raw)
    if k in cache:
        return cache[k]
    out, reason = runner.run_inprocess(vid, raw, log_path=LOG)
    cache[k] = [out, reason]
    return cache[k]


def battery(probes, variants=VARIANTS, show_all=False):
    """probes: list of (name, raw). Prints oracle-mismatch table."""
    cache = load_cache()
    rows = []
    for name, raw in probes:
        ok, why, lone = ref.verify(raw)
        exp = "ACCEPT" if ok else "REJECT"
        res = {}
        for v in variants:
            res[v] = run(v, raw, cache)
        save_cache(cache)
        rows.append((name, raw, exp, why, res))
    for name, raw, exp, why, res in rows:
        bad = {v: r for v, r in res.items() if r[0] != exp}
        if bad or show_all:
            print("%-28s exp=%s (%s) lone=%s" % (name, exp, why[:40], ref.verify(raw)[2]))
            for v, r in sorted(bad.items()):
                print("     %s -> %s | %s" % (v, r[0], r[1][:110]))
    return rows
