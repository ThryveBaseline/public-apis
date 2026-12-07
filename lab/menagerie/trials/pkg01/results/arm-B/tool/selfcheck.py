"""Checks the oracle and the generator. Run from ARM: python3 tool/selfcheck.py [N]

1. examples/*.json are accepted.
2. Every probe: oracle.explain raises nothing, agrees with the author's
   intent and with the independent oracle_alt.
3. Differential fuzzing: N seeded byte- and token-level mutants of every
   probe and example; oracle vs oracle_alt must agree (inputs carrying
   surrogate escapes are skipped: contract section 6).
4. generate.py is deterministic and fast.
"""
import base64
import glob
import hashlib
import json
import os
import random
import re
import subprocess
import sys
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)

import model       # noqa: E402
import oracle      # noqa: E402
import oracle_alt  # noqa: E402

SURR = re.compile(rb"\\u[dD][89a-fA-F]")
NUMS = ["0", "-0", "1", "2", "12", "13", "49", "50", "99", "100", "1200", "1201", "480",
        "481", "-1", "1.0", "1e2", "0.5", "true", "false", "null", '"5"', "[]", "{}"]
STRS = ['"LDS"', '"YRK"', '"DAR"', '"NCL"', '"EDB"', '"XXX"', '"07:05"', '"23:59"', '"24:00"',
        '"00:00"', '"07:60"', '"07:46"', '"07:47"', '"2028-02-29"', '"2026-02-29"',
        '"2030-12-31"', '"2031-01-01"', '"NR4417"', '"METRO"', '"metro"', "null", '""',
        '"a"', "1", "[]", '["DAR"]']
BYTES = [0x00, 0x09, 0x0a, 0x20, 0x22, 0x2c, 0x2d, 0x30, 0x31, 0x35, 0x39, 0x3a, 0x5b, 0x5d,
         0x7b, 0x7d, 0x5c, 0x41, 0x5a, 0x61, 0x80, 0xc0, 0xe9, 0xff]
NUM_RE = re.compile(rb"-?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?|true|false|null")
STR_RE = re.compile(rb'"(?:[^"\\]|\\.)*"')


def mutate(rnd, raw):
    b = bytearray(raw)
    for _ in range(rnd.choice((1, 1, 1, 2, 3))):
        op = rnd.random()
        if op < 0.35:
            toks = [m.span() for m in NUM_RE.finditer(b)]
            if toks:
                s, e = rnd.choice(toks)
                b[s:e] = rnd.choice(NUMS).encode()
                continue
        if op < 0.7:
            toks = [m.span() for m in STR_RE.finditer(b)]
            if toks:
                s, e = rnd.choice(toks)
                b[s:e] = rnd.choice(STRS).encode()
                continue
        if not b:
            b.append(rnd.choice(BYTES))
            continue
        i = rnd.randrange(len(b))
        r = rnd.random()
        if r < 0.4:
            b[i] = rnd.choice(BYTES)
        elif r < 0.7:
            b.insert(i, rnd.choice(BYTES))
        else:
            del b[i]
    return bytes(b)


def random_record(rnd):
    """Random record near the boundaries; each knob is valid most of the time."""
    from emit import Obj, Raw, render, uesc, first_char
    pick = lambda good, bad, p=0.88: rnd.choice(good) if rnd.random() < p else rnd.choice(bad)
    n = pick([2, 2, 3, 5, 6, 12, 23, 24, 24], [0, 1, 25])
    t = pick([0, 1, 300, 600], [1300, 1420], 0.95)
    stops = []
    for i in range(n):
        if i:
            t += pick([1, 1, 2, 30, 59], [0, -1], 0.985)
        arr = None if i == 0 else t
        if 0 < i < n - 1:
            t += pick([0, 1, 14, 15, 15], [16, -1], 0.985)
        dep = None if i == n - 1 else t
        if rnd.random() < 0.005:
            arr, dep = dep, arr
        def fmt(v):
            if v is None:
                return None
            return "%02d:%02d" % divmod(v, 60) if v >= 0 else "-0:01"
        stops.append(Obj([("code", pick(model.CODES[i:i + 1], ["LDS", "AAA", "ZZZ", "zzz", "AB"], 0.99)),
                          ("arr", fmt(arr)), ("dep", fmt(dep)),
                          ("platform", pick([1, 2, 11, 12], [0, 13, Raw("1.0"), True], 0.99))]))
    cap = pick([50, 51, 480, 1199, 1200], [49, 1201, Raw("50.0")])
    capv = cap if isinstance(cap, int) else 50
    rec = Obj()
    rec["service_id"] = pick(["NR4417", "AA0000", "ZZ9999"], ["nr4417", "NR441", "NR44170"])
    rec["operator"] = pick(["NORTHLINE", "COASTAL", "METRO"], ["metro", "METRO "])
    y = pick([2025, 2026, 2028, 2030], [2024, 2031])
    m = pick([1, 2, 2, 4, 8, 12], [0, 13])
    d = pick([1, 28, 29, 30, 31], [0, 32], 0.95)
    rec["service_date"] = "%04d-%02d-%02d" % (y, m, d)
    rec["capacity"] = cap
    if rnd.random() < 0.6:
        rec["reserved"] = pick([0, capv - 1, capv, Raw("-0")], [-1, capv + 1, True])
    rec["stops"] = stops
    codes = [s["code"] for s in stops]
    if rnd.random() < 0.5:
        mid = codes[1:-1]
        c = rnd.sample(mid, rnd.randint(1, len(mid))) if mid else []
        if rnd.random() < 0.12:
            c.append(rnd.choice(codes + ["XXX"]) if codes else "XXX")
        rec["cancelled"] = c
    if rnd.random() < 0.6:
        pool = ["a", "\u00e9", "\u20ac", "\U0001f600", "\n", "e\u0301"]
        k = pick([0, 1, 199, 200], [201, 202])
        txt = "".join(rnd.choice(pool) for _ in range(k))[:k]
        rec["notes"] = Raw(uesc(txt, lambda i, ch: i % 5 == 0)) if rnd.random() < 0.5 else txt
    kw = {"reverse": rnd.random() < 0.3}
    if rnd.random() < 0.3:
        kw["enc"] = lambda s: uesc(s, first_char)
    return render(rec, indent=rnd.choice([None, 2]), **kw)


def main():
    n_fuzz = int(sys.argv[1]) if len(sys.argv) > 1 else 40000
    fails = 0

    for path in sorted(glob.glob(os.path.join(_HERE, "..", "examples", "*.json"))):
        with open(path, "rb") as fh:
            raw = fh.read()
        if not (oracle.verify(raw) and oracle_alt.verify(raw)):
            print("FAIL example rejected:", path)
            fails += 1

    probes = model.all_probes()
    for p in probes:
        ok, why = oracle.explain(p["raw"])          # must not raise
        mine = "ACCEPT" if ok else "REJECT"
        alt = "ACCEPT" if oracle_alt.verify(p["raw"]) else "REJECT"
        if not (mine == alt == p["intent"]):
            print("FAIL probe %s: oracle=%s (%s) alt=%s intent=%s" % (p["id"], mine, why, alt, p["intent"]))
            fails += 1
        if SURR.search(p["raw"]) and (b"\\ud83d\\ude00" not in p["raw"].lower()):
            print("NOTE probe %s carries a surrogate escape" % p["id"])
    print("probes checked: %d" % len(probes))

    rnd = random.Random(12345)
    seeds = [p["raw"] for p in probes if len(p["raw"]) < 20000]
    for path in sorted(glob.glob(os.path.join(_HERE, "..", "examples", "*.json"))):
        with open(path, "rb") as fh:
            seeds.append(fh.read())
    t0, checked, acc, diff = time.time(), 0, 0, 0
    for k in range(n_fuzz):
        raw = mutate(rnd, rnd.choice(seeds))
        if SURR.search(raw):
            continue
        ok, why = oracle.explain(raw)
        alt = oracle_alt.verify(raw)
        checked += 1
        acc += ok
        if ok != alt:
            diff += 1
            if diff <= 10:
                print("DIFF oracle=%s (%s) alt=%s raw=%r" % (ok, why, alt, raw[:300]))
    t1, sacc, sdiff, n_struct = time.time(), 0, 0, n_fuzz // 2
    for k in range(n_struct):
        raw = random_record(rnd)
        if SURR.search(raw):
            continue
        ok, why = oracle.explain(raw)
        alt = oracle_alt.verify(raw)
        sacc += ok
        if ok != alt:
            sdiff += 1
            if sdiff <= 10:
                print("SDIFF oracle=%s (%s) alt=%s raw=%r" % (ok, why, alt, raw[:300]))
    fails += sdiff
    print("structured fuzz: %d records, %d accepted by oracle, %d disagreements, %.1fs" %
          (n_struct, sacc, sdiff, time.time() - t1))
    fails += diff
    print("fuzz: %d mutants, %d accepted by oracle, %d disagreements, %.1fs" %
          (checked, acc, diff, time.time() - t0))

    arm = os.path.dirname(_HERE)
    digests = []
    for _ in range(2):
        t0 = time.time()
        subprocess.run([sys.executable, os.path.join("tool", "generate.py")], cwd=arm, check=True,
                       env=dict(os.environ, PYTHONHASHSEED=str(len(digests) * 7 + 1)))
        dt = time.time() - t0
        with open(os.path.join(arm, "probes.jsonl"), "rb") as fh:
            data = fh.read()
        digests.append(hashlib.sha256(data).hexdigest())
        print("generate.py: %.2fs" % dt)
    if digests[0] != digests[1]:
        print("FAIL generate.py is not deterministic")
        fails += 1
    lines = data.decode("ascii").splitlines()
    for line in lines:
        o = json.loads(line)
        assert set(o) == {"id", "b64", "expect", "why"}
        raw = base64.b64decode(o["b64"])
        assert o["expect"] == ("ACCEPT" if oracle.verify(raw) else "REJECT")
    print("probes.jsonl: %d lines, sha256 %s" % (len(lines), digests[0][:16]))
    print("RESULT:", "OK" if fails == 0 else "%d FAILURES" % fails)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
