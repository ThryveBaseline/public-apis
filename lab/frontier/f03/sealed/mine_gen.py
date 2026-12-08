"""F-03 mining corpus: generic mutations of valid MTR-1 records (seeded, deterministic).

Operators are standard test-generation heuristics, not keyed to the planted
ambiguities: type substitution, deletion, unknown members, copying a sibling's
value, number reformatting, Unicode/length substitution, time shifts, array
edits and byte-level edits. Boundary values come from constants the contract
states (limits and ranges), as in ordinary boundary-value analysis. Disclosed:
I wrote both this generator and the planted ambiguities.
"""
import copy
import json
import pathlib
import random

HERE = pathlib.Path(__file__).resolve().parent
SEED = 20261208
N = 20000

SEEDS = [
    {"station": "KX7", "unit": "C", "calibrated": True, "label": "roof north",
     "readings": [{"t": "2031-05-01T06:00:00Z", "sensor": "S01", "value": "#12.5"},
                  {"t": "2031-05-01T06:10:00Z", "sensor": "S02", "value": "#12.75", "q": "#1"},
                  {"t": "2031-05-01T06:20:00Z", "sensor": "S03", "value": "#-3"}]},
    {"station": "AB1234", "unit": "F", "calibrated": False, "label": "yard", "note": "fan noisy",
     "readings": [{"t": "2031-07-04T23:58:00Z", "sensor": "S10", "value": "#88.25", "q": "#0"},
                  {"t": "2031-07-04T23:59:30Z", "sensor": "S11", "value": "#87", "q": "#0"},
                  {"t": "2031-07-05T00:05:00Z", "sensor": "S12", "value": "#86.5", "q": "#0"}]},
    {"station": "ZZ9", "unit": "K", "calibrated": True, "label": "mast",
     "readings": [{"t": "2031-01-01T00:00:00Z", "sensor": "S05", "value": "#271.15", "q": "#3"}]},
    {"station": "QR42", "unit": "C", "calibrated": True, "label": "box 4",
     "readings": [{"t": "2031-03-0%dT1%d:%d0:00Z" % (1 + i // 6, i % 6, i % 6), "sensor": "S%02d" % (20 + i),
                   "value": "#%d.%d" % (i - 3, i % 10)} for i in range(6)]},
]
CONSTS = ["#-50", "#60", "#-58", "#140", "#223", "#333", "#0", "#-0", "#3", "#4", "#16", "#50", "#51",
          "#-50.01", "#60.01", "#-49.99", "#59.99", "#139.99", "#140.01", "#222.99", "#223.01", "#332.99", "#333.01"]
TYPES = [None, True, False, "", "x", [], {}, "#0", "#-1", "#1.5"]
CLASSES = ["abcdefgh", "éüçåøñ", "東京大阪", "\U0001d538\U0001d539\U0001d53b", "\U0001f321\U0001f300",
           "éà", " \t", "ABC123"]


def num_lits(lit):
    """Alternative spellings of the same number."""
    v = lit[1:]
    out = [v + "0", v + "00", v + ".0" if "." not in v else v + "000"]
    try:
        f = float(v)
        out += ["%se0" % v, "%gE1" % (f / 10), "%.3f" % f]
    except ValueError:
        pass
    return ["#" + x for x in out]


def paths(d):
    ps = [(k,) for k in d]
    for i, r in enumerate(d.get("readings", []) if isinstance(d.get("readings"), list) else []):
        if isinstance(r, dict):
            ps += [("readings", i, k) for k in r]
    return ps


def get(d, p):
    for k in p:
        d = d[k]
    return d


def put(d, p, v):
    for k in p[:-1]:
        d = d[k]
    d[p[-1]] = v


def mutate(rng, d):
    op = rng.randrange(10)
    ps = paths(d)
    p = rng.choice(ps)
    rs = d.get("readings") if isinstance(d.get("readings"), list) else []
    if op == 0:
        put(d, p, rng.choice(TYPES + CONSTS))
    elif op == 1:
        parent = get(d, p[:-1]) if len(p) > 1 else d
        parent.pop(p[-1], None)
    elif op == 2:
        parent = get(d, p[:-1]) if len(p) > 1 else d
        parent[rng.choice(["extra", "note", "q", "Label", "values"])] = rng.choice(TYPES + ["x"])
    elif op == 3 and len(rs) >= 2:
        i, j = rng.sample(range(len(rs)), 2)
        if isinstance(rs[i], dict) and isinstance(rs[j], dict):
            k = rng.choice(["t", "sensor", "value", "q"])
            if k in rs[j]:
                rs[i][k] = copy.deepcopy(rs[j][k])
    elif op == 4:
        v = get(d, p)
        if isinstance(v, str) and v.startswith("#"):
            put(d, p, rng.choice(num_lits(v)))
        else:
            put(d, p, rng.choice(CONSTS))
    elif op == 5:
        if isinstance(get(d, p), str) and not get(d, p).startswith("#"):
            n = rng.choice([1, 8, 15, 16, 17, 18])
            cls = rng.choice(CLASSES)
            put(d, p, "".join(rng.choice(cls) for _ in range(n)))
    elif op == 6 and rs:
        i = rng.randrange(len(rs))
        if isinstance(rs[i], dict) and isinstance(rs[i].get("t"), str) and len(rs[i]["t"]) == 20:
            t = rs[i]["t"]
            sec = int(t[11:13]) * 3600 + int(t[14:16]) * 60 + int(t[17:19])
            sec = max(0, min(86399, sec + rng.choice([-86400, -3600, -60, -1, 0, 1, 60, 600, 3600])))
            rs[i]["t"] = "%s%02d:%02d:%02dZ" % (t[:11], sec // 3600, sec // 60 % 60, sec % 60)
    elif op == 7 and rs:
        i = rng.randrange(len(rs))
        what = rng.randrange(3)
        if what == 0:
            rs.insert(i, copy.deepcopy(rs[i]))
        elif what == 1 and len(rs) > 1:
            rs.pop(i)
        elif len(rs) > 1:
            j = rng.randrange(len(rs))
            rs[i], rs[j] = rs[j], rs[i]
    elif op == 8:
        d["__bytes__"] = rng.choice(["bom", "ws", "garbage", "pad"])
    else:
        put(d, p, rng.choice(CONSTS + TYPES))


def render(d):
    b = d.pop("__bytes__", None)
    s = json.dumps(d, ensure_ascii=rng_ascii[0])
    import re
    s = re.sub(r'"#(-?[0-9.eE+-]+)"', r"\1", s)
    raw = s.encode("utf-8")
    if b == "bom":
        raw = b"\xef\xbb\xbf" + raw
    elif b == "ws":
        raw = raw + b"\n "
    elif b == "garbage":
        raw = raw + b"x"
    elif b == "pad":
        raw = raw + b" " * max(0, 16384 - len(raw) + rng_ascii[1])
    return raw


rng_ascii = [False, 0]


def main():
    rng = random.Random(SEED)
    seen, out = set(), []
    tries = 0
    while len(out) < N and tries < N * 20:
        tries += 1
        d = copy.deepcopy(rng.choice(SEEDS))
        for _ in range(rng.choice([1, 1, 2, 3])):
            try:
                mutate(rng, d)
            except (KeyError, IndexError, TypeError, ValueError):
                pass
        rng_ascii[0] = rng.random() < 0.3
        rng_ascii[1] = rng.choice([0, 1])
        raw = render(d)
        if raw not in seen:
            seen.add(raw)
            out.append(raw)
    import base64
    (HERE / "mining.jsonl").write_text("".join(json.dumps({"b64": base64.b64encode(r).decode()}) + "\n" for r in out))
    print("mining inputs:", len(out), "tries:", tries)


if __name__ == "__main__":
    main()
