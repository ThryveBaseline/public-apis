"""Audit every valid draw and every mutant candidate the harness builds, not only the 250 kept."""
import sys, json, pathlib, importlib.util, collections, random
sys.path.insert(0, sys.argv[4])
from ref import ref_verdict, has_lone_surrogate_escape
spec = importlib.util.spec_from_file_location("pg", sys.argv[1]); pg = importlib.util.module_from_spec(spec); spec.loader.exec_module(pg)
from hypothesis import settings, given, Phase, HealthCheck, seed as hseed
from hypothesis_jsonschema import from_schema
schema = json.load(open(sys.argv[2]))
examples = [json.loads(p.read_text()) for p in sorted(pathlib.Path(sys.argv[3]).glob("*.json"))]
mode = sys.argv[5]
oracle, val = pg.make_oracle(schema)
if mode == "derandomized":
    docs = pg.draws(schema, 600)
else:
    docs = []
    for sd in range(int(sys.argv[6])):
        @hseed(sd * 7919 + 13)
        @settings(max_examples=150, database=None, deadline=None, phases=[Phase.generate], suppress_health_check=list(HealthCheck))
        @given(from_schema(schema))
        def collect(x): docs.append(x)
        collect()
bad = collections.Counter(); nvalid = nmut = 0; seen = set()
for obj in examples + docs:
    raw = pg.ser(obj)
    if raw in seen: continue
    seen.add(raw)
    if not oracle(raw): continue
    nvalid += 1
    ok, why = ref_verdict(raw)
    if not ok: bad["valid draw rejected by ref: " + why] += 1; print("BAD VALID", why, raw[:200])
    locs = []; pg.walk(schema, type(val), obj, schema, [], locs)
    for path, inst, sch in locs:
        for kw, new in pg.mutants(obj, path, inst, sch):
            r = pg.ser(new)
            if r in seen or oracle(r): continue
            seen.add(r); nmut += 1
            ok, why = ref_verdict(r)
            if ok and not has_lone_surrogate_escape(r):
                bad["mutant (%s) accepted by ref" % kw] += 1
                if bad["mutant (%s) accepted by ref" % kw] <= 3: print("BAD MUTANT", kw, path, r[:300])
print(mode, "valid docs:", nvalid, "mutants:", nmut, "disagreements:", dict(bad) or 0)
