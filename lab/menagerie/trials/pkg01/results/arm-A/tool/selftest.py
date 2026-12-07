"""Checks for the probe tool. Run from ARM:  python3 tool/selftest.py [fuzz-count]

1. the three examples are accepted;
2. every probe's hand-written intent equals the oracle's verdict;
3. an independent second implementation (altoracle.py) agrees with the oracle
   on every probe and on a deterministic fuzz corpus of structural and byte
   mutations of valid records;
4. the oracle's parser agrees with the json module on the same corpus;
5. the semantic checker never raises (verify would hide that as REJECT);
6. the layer-3 rows really cover every allowed pair of boundary values;
7. generate.py output is deterministic, <= budget lines, well formed.
"""
import base64
import copy
import hashlib
import json
import os
import random
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ARM = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import oracle  # noqa: E402
from altoracle import alt_verify  # noqa: E402

kit = oracle._load("probekit")
model = oracle.model
sj = oracle.strictjson
FAIL = []


def fail(msg):
    FAIL.append(msg)
    print("FAIL:", msg)


def strict_pipeline(raw):
    """verify() without the catch-all, so unexpected exceptions surface."""
    if len(raw) > model.MAX_BYTES or raw.startswith(b"\xef\xbb\xbf"):
        return False
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return False
    try:
        doc = sj.loads(text)
    except sj.JSONError:
        return False
    return model.validate(doc)


def compare(raw, label):
    a = oracle.verify(raw)
    try:
        s = strict_pipeline(raw)
    except Exception as e:  # noqa: BLE001
        fail("%s: semantic layer raised %r" % (label, e))
        s = None
    b = alt_verify(raw)
    if s is not None and s != a:
        fail("%s: verify %s but strict pipeline %s" % (label, a, s))
    if a != b:
        fail("%s: oracle %s, altoracle %s: %r" % (label, a, b, raw[:300]))
    return a


# ---------------------------------------------------------------- parser differential

def _plain(v):
    if getattr(type(v), "json_number", False):
        return int(v.text) if v.is_integer_syntax and len(v.text) < 4000 else float(v.text)
    if isinstance(v, dict):
        return {k: _plain(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_plain(x) for x in v]
    return v


def parser_diff(text, label):
    try:
        parsed = sj.loads(text)
    except sj.JSONError:
        mine = ("err",)
    else:
        try:
            mine = ("ok", _plain(parsed))
        except RecursionError:
            return  # deeper than the json module can go; parse success checked elsewhere

    def hook(pairs):
        if len({k for k, _ in pairs}) != len(pairs):
            raise KeyError("dup")
        return dict(pairs)

    def const(x):
        raise KeyError(x)
    try:
        ref = ("ok", json.loads(text, object_pairs_hook=hook, parse_constant=const))
    except (ValueError, KeyError, RecursionError) as e:
        if "integer string conversion" in str(e):
            return
        ref = ("err",)
    if mine[0] != ref[0] or (mine[0] == "ok" and json.dumps(mine[1], sort_keys=True) != json.dumps(ref[1], sort_keys=True)):
        fail("%s: parser differs from json module (%s vs %s): %r" % (label, mine[0], ref[0], text[:200]))


# ---------------------------------------------------------------- fuzz corpus

INTS = [-1, 0, 1, 2, 11, 12, 13, 14, 15, 16, 23, 24, 49, 50, 51, 311, 312, 479, 480, 481,
        1199, 1200, 1201, 10 ** 20]
RAWS = ["1.0", "50.0", "1e2", "-0", "0.5", "1E3", "12e0", "-1", "0", "480.00", "NaN", "Infinity",
        "-Infinity", "01", "+1", "true", "false", "null", "[]", "{}", '"\\u0041AA"', '"\\ud83d\\ude80"']
STRS = ["00:00", "23:59", "24:00", "07:60", "7:05", "12:30", "12:31", "12:45", "12:46", "07:05\n",
        "2025-01-01", "2030-12-31", "2028-02-29", "2027-02-29", "2024-12-31", "2031-01-01",
        "2026-04-31", "2026-3-14", "AAA", "aaa", "AB", "ABCD", "ZZZ", "LDS", "YRK", "EDB", "NR4417",
        "nr4417", "AA0000", "ZZ9999", "AA00000", "NORTHLINE", "COASTAL", "METRO", "metro", "", "x" * 199,
        "x" * 200, "x" * 201, "\u00e9" * 200, "\U0001F686" * 201, "\u0663\u0663\u0663"]
NAMES = list(model.REQUIRED) + list(model.OPTIONAL) + list(model.STOP_MEMBERS) + ["extra", "Notes"]
BYTES = [b"\xff", b"\xc0\xaf", b"\xed\xa0\x80", b"\xe2\x82", b" ", b"\t", b"\x0c", b"\x00", b",",
         b"}", b"]", b'"', b"\\", b"\xef\xbb\xbf", "\u00e9".encode(), "\U0001F686".encode(), b"\r\n",
         b"\xa0", b"\xc2\xa0", b"\xf4\x90\x80\x80"]


def rand_params(rng):
    n = rng.randint(2, 24)
    p = dict(model.NORMAL)
    p.update({
        "sid": rng.choice(["NR4417", "AA0000", "ZZ9999", "QX1234"]),
        "op": rng.choice(model.OPERATORS),
        "date": rng.choice(["2025-01-01", "2030-12-31", "2028-02-29", "2026-07-31", "2029-11-30"]),
        "cap": rng.choice([50, 51, 480, 1199, 1200]),
        "n": n,
        "timing": rng.choice(list(model.TIMINGS)),
        "plat": rng.choice(["one", "twelve", "mixed"]),
        "canc": rng.choice(["absent", "one", "all"]) if n >= 3 else "absent",
        "notes": rng.choice(["absent", "empty", "max_ascii", "max_wide", "short"]),
        "codes": rng.choice(["plain", "edge"]),
    })
    p["res"] = rng.choice(["absent", "zero", "full", rng.randint(0, p["cap"])])
    if p["notes"] == "short":
        p["notes"] = "Quiet coach A."
    return p


def paths(v, pre=()):
    out = [pre]
    if isinstance(v, dict):
        for k, x in v.items():
            out += paths(x, pre + (k,))
    elif isinstance(v, list):
        for i, x in enumerate(v):
            out += paths(x, pre + (i,))
    return out


def rand_value(rng, rec):
    r = rng.random()
    if r < 0.3:
        return rng.choice(INTS)
    if r < 0.5:
        return kit.Raw(rng.choice(RAWS))
    if r < 0.85:
        return rng.choice(STRS)
    st = rec.get("stops") if isinstance(rec, dict) else None
    codes = [s.get("code") for s in st if isinstance(s, dict)] if isinstance(st, list) else []
    return rng.choice([None, True, False, [], {}, codes[:], codes[1:2], codes[:1], codes[-1:],
                       codes[1:3] * 2])


def shift(t, d):
    if not isinstance(t, str) or len(t) != 5:
        return t
    m = int(t[:2]) * 60 + int(t[3:]) + d
    return "%02d:%02d" % divmod(max(0, min(m, 1439)), 60)


def mutate(rng, rec):
    op = rng.randrange(9)
    ps = [p for p in paths(rec) if p]
    if not ps:
        return rec
    path = rng.choice(ps)
    parent = kit.getp(rec, path[:-1])
    if op <= 2:
        parent[path[-1]] = rand_value(rng, rec)
    elif op == 3 and isinstance(parent, dict):
        del parent[path[-1]]
    elif op == 3 and isinstance(parent, list):
        del parent[path[-1]]
    elif op == 4 and isinstance(parent, dict):
        parent[rng.choice(NAMES)] = rand_value(rng, rec)
    elif op == 5:
        st = rec.get("stops")
        if isinstance(st, list) and st and isinstance(st[0], dict):
            s = rng.choice(st)
            if isinstance(s, dict):
                k = rng.choice(["arr", "dep"])
                s[k] = shift(s.get(k), rng.choice([-16, -15, -2, -1, 1, 2, 15, 16]))
    elif op == 6:
        st = rec.get("stops")
        if isinstance(st, list) and len(st) >= 2:
            i, j = rng.randrange(len(st)), rng.randrange(len(st))
            choice = rng.randrange(3)
            if choice == 0:
                st[i], st[j] = st[j], st[i]
            elif choice == 1:
                st.insert(i, copy.deepcopy(st[j]))
            else:
                del st[i]
    elif op == 7:
        st = rec.get("stops")
        codes = [s.get("code") for s in st if isinstance(s, dict)] if isinstance(st, list) else []
        if codes:
            rec["cancelled"] = [rng.choice(codes) for _ in range(rng.randint(1, 4))]
    elif op == 8 and isinstance(parent, dict) and path[-1] in parent:
        items = list(parent.items())
        k = path[-1]
        items.insert(rng.randrange(len(items) + 1), (k, rng.choice([parent[k], rand_value(rng, rec)])))
        obj = kit.Obj(items)
        if len(path) == 1:
            return obj  # top-level object with a duplicate name; stop mutating
        kit.getp(rec, path[:-2])[path[-2]] = obj
    return rec


def byte_mutate(rng, data):
    r = rng.randrange(5)
    pos = rng.randrange(len(data) + 1)
    if r == 0:
        return data[:pos] + rng.choice(BYTES) + data[pos:]
    if r == 1 and data:
        return data[:pos] + data[pos + 1:]
    if r == 2 and data:
        return data[:pos] + bytes([rng.randrange(256)]) + data[pos + 1:]
    if r == 3:
        try:
            return kit.pad(data, rng.choice([model.MAX_BYTES - 1, model.MAX_BYTES, model.MAX_BYTES + 1]),
                           rng.choice(["start", "end", "inner"]))
        except ValueError:
            return data
    return data + rng.choice(BYTES)


def fuzz(count, seed=20261207):
    rng = random.Random(seed)
    acc = 0
    for it in range(count):
        p = rand_params(rng)
        rec = model.make_record(p)
        if isinstance(p["res"], int) and rng.random() < 0.1:
            p["res"] = p["cap"] + 1
            rec = model.make_record(p)
        k = rng.choice([0, 1, 1, 1, 2, 3])
        for _ in range(k):
            if isinstance(rec, kit.Obj):
                break
            rec = mutate(rng, rec)
        try:
            data = kit.encode(rec, rng.choice(list(kit.STYLES)))
        except (TypeError, UnicodeEncodeError):
            continue
        if rng.random() < 0.25:
            data = byte_mutate(rng, data)
        acc += compare(data, "fuzz#%d" % it)
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            continue
        parser_diff(text, "fuzz#%d" % it)
    return acc


# ---------------------------------------------------------------- main

def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    for name in ("valid-1.json", "valid-2.json", "valid-3.json"):
        raw = open(os.path.join(ARM, "examples", name), "rb").read()
        if not compare(raw, name):
            fail("%s rejected" % name)

    gen = oracle._load("probekit")  # noqa: F841
    ps = kit.ProbeSet(oracle.verify, limit=model.BUDGET)
    model.build_probes(kit, ps)
    for pid, intent, got in ps.mismatches:
        fail("probe %s: intent %s, oracle %s" % (pid, intent, got))
    for p in ps.items:
        compare(p["raw"], p["id"])
        try:
            parser_diff(p["raw"].decode("utf-8"), p["id"])
        except UnicodeDecodeError:
            pass
    print("probes built: %d (%d duplicates folded), intent mismatches: %d"
          % (len(ps.items), len(ps.duplicates), len(ps.mismatches)))

    # layer-3 coverage
    rows = kit.pairwise(model.FACTORS, model._allowed)
    names = [f[0] for f in model.FACTORS]
    missing = 0
    for i, (fa, la) in enumerate(model.FACTORS):
        for fb, lb in model.FACTORS[i + 1:]:
            for a in la:
                for b in lb:
                    if model._allowed({fa: a, fb: b}) and not any(r[fa] == a and r[fb] == b for r in rows):
                        missing += 1
    if missing:
        fail("%d allowed boundary pairs not covered" % missing)
    if any(not model._allowed(r) for r in rows):
        fail("a covering row breaks the constraint")
    print("pairwise: %d rows over %d factors, uncovered pairs: %d" % (len(rows), len(names), missing))

    # generate.py: determinism and format
    digests = []
    for _ in range(2):
        subprocess.run([sys.executable, os.path.join(HERE, "generate.py")], cwd=ARM, check=True,
                       stdout=subprocess.DEVNULL)
        digests.append(hashlib.sha256(open(os.path.join(ARM, "probes.jsonl"), "rb").read()).hexdigest())
    if digests[0] != digests[1]:
        fail("generate.py is not deterministic")
    lines = open(os.path.join(ARM, "probes.jsonl"), encoding="ascii").read().splitlines()
    ids = set()
    for ln in lines:
        o = json.loads(ln)
        if list(o) != ["id", "b64", "expect", "why"] or o["expect"] not in ("ACCEPT", "REJECT"):
            fail("bad line %r" % ln[:80])
        if o["id"] in ids:
            fail("duplicate id %s" % o["id"])
        ids.add(o["id"])
        raw = base64.b64decode(o["b64"])
        if oracle.verify(raw) != (o["expect"] == "ACCEPT"):
            fail("line %s expect disagrees with oracle" % o["id"])
    if len(lines) > model.BUDGET:
        fail("%d lines > budget" % len(lines))
    print("probes.jsonl: %d lines, deterministic: %s" % (len(lines), digests[0] == digests[1]))

    # exhaustive date and time grammars against the independent reading
    import datetime
    bad = 0
    for y in range(2023, 2033):
        for mo in range(0, 14):
            for d in range(0, 33):
                txt = "%04d-%02d-%02d" % (y, mo, d)
                try:
                    ref = datetime.date(2025, 1, 1) <= datetime.date(y, mo, d) <= datetime.date(2030, 12, 31)
                except ValueError:
                    ref = False
                if model._date_ok(txt) != ref:
                    bad += 1
                    fail("date %s: model %s, datetime %s" % (txt, model._date_ok(txt), ref))
    for h in range(0, 30):
        for mi in range(0, 65):
            txt = "%02d:%02d" % (h, mi)
            ref = h * 60 + mi if h < 24 and mi < 60 else None
            if model._time(txt) != ref:
                bad += 1
                fail("time %s" % txt)
    print("exhaustive date/time grammar checks: %d mismatches" % bad)

    acc = fuzz(count)
    print("fuzz: %d inputs, %d accepted by both" % (count, acc))
    print("RESULT:", "FAIL (%d)" % len(FAIL) if FAIL else "all checks passed")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
