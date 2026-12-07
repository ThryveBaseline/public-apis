import json, sys, copy, datetime, itertools, random
sys.path.insert(0, sys.argv[2])
from ref import ref_verdict
from jsonschema.validators import Draft202012Validator as V
schema = json.load(open(sys.argv[1]))
full = V(schema, format_checker=V.FORMAT_CHECKER)
loose = copy.deepcopy(schema); del loose["properties"]["stops"]["anyOf"]
nostops = V(loose, format_checker=V.FORMAT_CHECKER)
ex = json.load(open(sys.argv[3]))
bad = 0; n = 0
def cmp(v, doc, tag):
    global bad, n
    n += 1
    raw = json.dumps(doc).encode()
    if v.is_valid(json.loads(raw)) != ref_verdict(raw)[0]:
        bad += 1
        if bad < 15: print("DIFF", tag, ref_verdict(raw), raw[:160])
# dates
d = datetime.date(2024, 12, 20)
while d <= datetime.date(2031, 1, 10):
    cmp(full, dict(ex, service_date=d.isoformat()), "date"); d += datetime.timedelta(1)
for s in ["2025-02-29", "2026-02-29", "2100-02-29", "2025-13-01", "2025-00-10", "2025-1-01", "2025-01-01\n",
          "2025-04-31", "2025-06-31", "2028-02-30", "２025-01-01", "2025/01/01", "20250101", ""]:
    cmp(full, dict(ex, service_date=s), "date-bad")
# capacity / reserved
for c in [49, 50, 51, 480, 1199, 1200, 1201]:
    for r in [None, -1, 0, 1, c - 1, c, c + 1, 1200, 1201]:
        doc = dict(ex, capacity=c)
        if r is None: doc.pop("reserved", None)
        else: doc["reserved"] = r
        cmp(full, doc, "cap")
for c in range(50, 1201):
    cmp(full, dict(ex, capacity=c, reserved=c), "cap=res"); cmp(full, dict(ex, capacity=c, reserved=c + 1), "res>cap")
# notes
for ch in ["a", "é", "€", "😀", "\u0000", "\"", "\\"]:
    for L in [0, 1, 199, 200, 201]:
        cmp(full, dict(ex, notes=ch * L), "notes")
# service_id / operator
for sid in ["NR4417", "nr4417", "NR441", "NR44177", "N4417R", "NRR417", "ÑR4417", "NR４417", "NR4417\n", " NR4417"]:
    cmp(full, dict(ex, service_id=sid), "sid")
for op in ["NORTHLINE", "COASTAL", "METRO", "metro", "Metro", "METRO ", "", "NORTH"]:
    cmp(full, dict(ex, operator=op), "op")
for k, v in [("extra", 1), ("reserved", 1.5), ("capacity", "480"), ("notes", 5)]:
    cmp(full, dict(ex, **{k: v}), "misc")
# cancelled against a pooled timetable
tts = [t for b in schema["properties"]["stops"]["anyOf"] for t in b["enum"]]
pooled = next(t for t in tts if len(t) >= 9)
codes = [s["code"] for s in pooled]
base = dict(ex, stops=pooled)
for cx in [[], ["CXA"], ["CXA", "CXB"], ["CXA", "CXA"], codes[:1], codes[-1:], ["CXA", "CXB", "CXC", "CXD", "CXE"], ["ZZZ"], "CXA"]:
    cmp(full, dict(base, cancelled=cx), "cancelled")
# per-stop rules without the timetable enum
def tt3(t, dw, first="AAA"):
    return [{"code": first, "arr": None, "dep": "00:00", "platform": 1},
            {"code": "BBB", "arr": "%02d:%02d" % divmod(t, 60), "dep": "%02d:%02d" % divmod(t + dw, 60) if t + dw < 1440 else "23:59", "platform": 2},
            {"code": "CCC", "arr": "23:59", "dep": None, "platform": 3}]
for t in range(1, 1440):
    for dw in [-1, 0, 1, 14, 15, 16, 17] if t % 7 == 0 or t > 1400 or t < 30 else [0, 15, 16]:
        if t + dw >= 1439 or t + dw < 1: continue
        cmp(nostops, dict(ex, stops=tt3(t, dw)), "dwell")
s0 = ex["stops"]
variants = []
for i in range(len(s0)):
    for k, vals in [("arr", [None, "07:5", "24:00", "07:60", 7, "7:05"]), ("dep", [None, "", "ab:cd"]),
                    ("platform", [0, 1, 12, 13, 2.0, True, "1"]), ("code", ["ab", "ABCD", "AB1", "abc", "ÀBC"])]:
        for v in vals:
            st = copy.deepcopy(s0); st[i][k] = v; variants.append(st)
    st = copy.deepcopy(s0); del st[i]["platform"]; variants.append(st)
    st = copy.deepcopy(s0); st[i]["x"] = 1; variants.append(st)
variants += [s0[:1], s0 + [copy.deepcopy(s0[-1])], [s0[0], s0[-1]], [s0[-1], s0[0]], [s0[0]] * 2]
for st in variants:
    cmp(nostops, dict(ex, stops=st), "stop-rules")
print("exactness checks:", n, "disagreements:", bad)
