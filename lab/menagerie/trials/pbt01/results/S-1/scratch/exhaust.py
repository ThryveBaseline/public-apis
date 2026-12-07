import sys, random, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_schema as B
from jsonschema.validators import Draft202012Validator as D
rng = random.Random(5); t0 = time.time()
hm = lambda m: "%02d:%02d" % divmod(m, 60)
def pairs(near):
    for a in range(1440):
        for d in range(-near, near + 20):
            if 0 <= a + d < 1440: yield a, a + d
    for _ in range(200000): yield rng.randrange(1440), rng.randrange(1440)
V0, V22 = D(B.later_than(0)), D(B.later_than(22)); pad = [{}] * 22
n = bad = 0
for a, b in pairs(3):
    n += 1
    if V0.is_valid([{"dep": hm(a)}, {"arr": hm(b)}]) != (b > a): bad += 1
    if n % 4 == 0 and V22.is_valid(pad + [{"dep": hm(a)}, {"arr": hm(b)}]) != (b > a): bad += 1
print("order: pairs", n, "mismatches", bad, round(time.time() - t0), "s", flush=True)
Vd = D(B.dwell()); n = bad = 0
for a, b in pairs(3):
    n += 1
    if Vd.is_valid({"arr": hm(a), "dep": hm(b)}) != (a <= b <= a + 15): bad += 1
print("dwell: pairs", n, "mismatches", bad, round(time.time() - t0), "s", flush=True)
Vr = D(B.rescap()); n = bad = 0
for c in range(50, 1201):
    for r in range(0, 1201):
        n += 1
        if Vr.is_valid({"capacity": c, "reserved": r}) != (r <= c): bad += 1
print("reserved<=capacity: all pairs", n, "mismatches", bad, round(time.time() - t0), "s", flush=True)
