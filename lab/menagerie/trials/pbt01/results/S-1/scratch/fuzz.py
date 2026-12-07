"""Boundary fuzzer: schema verdict (jsonschema 4.21.1, format checking) vs reference verdict.

usage: fuzz.py SCHEMA.json N_PER_BASE SEED
"""
import copy
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ref import ref_verdict  # noqa: E402
import build_schema  # noqa: E402
from jsonschema.validators import Draft202012Validator  # noqa: E402

schema = json.load(open(sys.argv[1]))
N = int(sys.argv[2])
rng = random.Random(int(sys.argv[3]))
V = Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER)

ARM = os.path.dirname(HERE)
bases = [json.load(open(os.path.join(ARM, "examples", f)))
         for f in sorted(os.listdir(os.path.join(ARM, "examples")))]
for stops, cap, opts in build_schema.seeds():
    d = {"service_id": "QX1234", "operator": "METRO", "service_date": "2028-02-29",
         "capacity": cap or 700, "stops": stops}
    if len(stops) > 2:
        d["cancelled"] = [stops[1]["code"]]
    bases.append(d)
# extra random valid bases
for _ in range(40):
    n = rng.randint(2, 24)
    codes = build_schema.rand_codes(rng, n, near=rng.random() < 0.5)
    stops = build_schema.make_stops(rng, n, codes,
                                    gap_pick=lambda i: rng.choice([1, 1, 2, 15, 16, 30]),
                                    dwell_pick=lambda i: rng.choice([0, 1, 14, 15]))
    d = {"service_id": "AB0000", "operator": "COASTAL", "service_date": "2025-01-01",
         "capacity": rng.randint(50, 1200), "stops": stops}
    if rng.random() < 0.7:
        d["reserved"] = rng.randint(0, d["capacity"])
    mids = [s["code"] for s in stops[1:-1]]
    if mids and rng.random() < 0.7:
        d["cancelled"] = rng.sample(mids, rng.randint(1, len(mids)))
    bases.append(d)


def tstr(m):
    return "%02d:%02d" % divmod(m, 60)


def tmin(t):
    return int(t[:2]) * 60 + int(t[3:])


ODD_TIMES = ["24:00", "23:60", "7:05", "07:5", "07:05\n", " 07:05", "07:05 ", "0705", "07-05",
             "０７:05", "00:00", "23:59", "", "07:05:00", 7, None, True]
ODD_DATES = ["2026-02-29", "2025-04-31", "2028-02-29", "2024-12-31", "2031-01-01", "2025-13-01",
             "2025-1-01", "2025-01-01\n", "2030-12-31", "2025-00-10", "2029-02-29", "2028-02-30",
             "2027-06-31", "2027-06-30", "2025-01-32", "2025/01/01", "２025-01-01"]
ODD_CODES = ["abc", "ABCD", "AB", "AB1", "ABC\n", "ÅBC", ""]
ODD_IDS = ["NR441", "NR44170", "nr4417", "N14417", "NR4417\n", "NRR417", "NR４417"]


def mutate(d0):
    try:
        return _mutate(copy.deepcopy(d0))
    except (KeyError, TypeError, ValueError, IndexError, AttributeError):
        return d0


def _mutate(d):
    st = d["stops"]
    n = len(st)
    k = rng.randrange(n)
    r = rng.randrange(40)
    if r == 0:  # shift a time by a small amount
        f = rng.choice(["arr", "dep"])
        if st[k][f] is not None:
            m = tmin(st[k][f]) + rng.choice([-16, -15, -2, -1, 1, 2, 15, 16])
            if 0 <= m < 1440:
                st[k][f] = tstr(m)
    elif r == 1 and 0 < k < n - 1:  # dwell edge
        st[k]["dep"] = tstr(min(1439, tmin(st[k]["arr"]) + rng.choice([14, 15, 16, -1, 0])))
    elif r == 2 and k > 0:  # arrival equal / one after previous departure
        prev = st[k - 1]["dep"]
        if prev is not None:
            st[k]["arr"] = tstr(min(1439, tmin(prev) + rng.choice([0, 1, -1])))
    elif r == 3:
        st[k][rng.choice(["arr", "dep"])] = rng.choice(ODD_TIMES)
    elif r == 4:  # duplicate code
        j = rng.randrange(n)
        st[k]["code"] = st[j]["code"]
    elif r == 5:  # near-duplicate code
        c = st[rng.randrange(n)]["code"]
        st[k]["code"] = c[:2] + rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    elif r == 6:
        st[k]["code"] = rng.choice(ODD_CODES)
    elif r == 7:  # cancelled: add first/last/other/duplicate
        c = d.setdefault("cancelled", [])
        choice = rng.randrange(5)
        if choice == 0:
            c.append(st[0]["code"])
        elif choice == 1:
            c.append(st[-1]["code"])
        elif choice == 2:
            c.append("".join(rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(3)))
        elif choice == 3 and c:
            c.append(c[0])
        elif n > 2:
            c.append(st[rng.randrange(1, n - 1)]["code"])
    elif r == 8:
        d["cancelled"] = rng.choice([[], None, "ABC", [1], [st[1]["code"].lower()]])
    elif r == 9:
        d["reserved"] = d["capacity"] + rng.choice([-1, 0, 1, 2])
    elif r == 10:
        d["capacity"] = rng.choice([49, 50, 51, 1199, 1200, 1201, 0, -50, True, "480", None])
    elif r == 11:
        d["reserved"] = rng.choice([-1, 0, 1, 1200, 1201, True, False, "1", None])
    elif r == 12:
        d["service_date"] = rng.choice(ODD_DATES)
    elif r == 13:
        y, m = rng.randint(2024, 2031), rng.randint(0, 13)
        d["service_date"] = "%04d-%02d-%02d" % (y, m, rng.randint(0, 32))
    elif r == 14:
        d["service_id"] = rng.choice(ODD_IDS)
    elif r == 15:
        d["operator"] = rng.choice(["metro", "Metro", "METRO ", "NORTH LINE", "", None, "COASTAL"])
    elif r == 16:  # role violations
        st[k][rng.choice(["arr", "dep"])] = None
    elif r == 17 and n > 2:  # drop a stop
        del st[rng.randrange(n)]
    elif r == 18:  # duplicate a stop at the end / truncate to 1
        if rng.random() < 0.5:
            st.append(copy.deepcopy(st[0]))
        else:
            del st[1:]
    elif r == 19:
        st[k]["platform"] = rng.choice([0, 1, 12, 13, -1, True, "4", None, 4.5])
    elif r == 20:
        d["notes"] = "x" * rng.choice([199, 200, 201])
    elif r == 21:
        d["notes"] = rng.choice(["\U0001F600", "é", "€"]) * rng.choice([100, 199, 200, 201])
    elif r == 22:
        d[rng.choice(["extra", "Notes", "cancelled ", "zz"])] = 1
    elif r == 23:
        del d[rng.choice(list(d))]
    elif r == 24:
        st[k]["extra"] = 1
    elif r == 25:
        del st[k][rng.choice(["code", "arr", "dep", "platform"])]
    elif r == 26 and n > 2:  # swap two stops (order)
        i, j = rng.sample(range(1, n - 1), 2) if n > 3 else (1, 1)
        st[i], st[j] = st[j], st[i]
    elif r == 27:  # move the whole schedule by minutes
        delta = rng.choice([-1, 1, 60, -60])
        for s in st:
            for f in ("arr", "dep"):
                if s[f] is not None:
                    m = tmin(s[f]) + delta
                    s[f] = tstr(m) if 0 <= m < 1440 else s[f]
    elif r == 28:
        d["stops"] = rng.choice([[], {}, None, "x", st * 2])
    elif r == 29:  # cancelled permutations of mids
        mids = [s["code"] for s in st[1:-1]]
        if mids:
            d["cancelled"] = rng.sample(mids, rng.randint(1, len(mids)))
    elif r == 30:  # arr later than dep within a middle stop
        if 0 < k < n - 1:
            st[k]["arr"], st[k]["dep"] = st[k]["dep"], st[k]["arr"]
    elif r == 31:
        d["stops"][k] = rng.choice([None, [], "stop", 1])
    elif r == 32:  # random time at a random place
        f = rng.choice(["arr", "dep"])
        if st[k][f] is not None:
            st[k][f] = tstr(rng.randrange(1440))
    elif r == 33:
        st[k]["code"] = "".join(rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(3))
    elif r == 34:  # remove reserved / cancelled / notes
        for f in ("reserved", "cancelled", "notes"):
            d.pop(f, None)
    else:
        pass  # unchanged (or several mutations below)
    return d


bad = []
count = 0
acc = 0
for b in bases:
    for _ in range(N):
        d = b
        for _ in range(rng.choice([1, 1, 1, 2, 3])):
            d = mutate(d)
        raw = json.dumps(d).encode()
        ok_ref, why = ref_verdict(raw)
        ok_sch = V.is_valid(json.loads(raw))
        count += 1
        acc += ok_ref
        if ok_ref != ok_sch:
            bad.append((ok_ref, ok_sch, why, raw[:400]))
print("cases", count, "ref-accepted", acc, "disagreements", len(bad))
for x in bad[:15]:
    print(x)
