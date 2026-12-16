"""Q1: table of a candidate module over the whole domain, compared with the reference table,
with each difference set matched against the frozen list of misreadings in q1_teeth.py.
Usage: q1_compare.py <candidate.py> <reference_table.tsv> <teeth.py> <out.json>"""
import sys, json, hashlib, importlib.util, os
cand, reft, teethp, out = sys.argv[1:5]
def load(p, n):
    sp = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
inputs = [('%s %02d:%02d' % (d, h, m), mi) for d in days for h in range(24) for m in (0, 15, 30, 45) for mi in range(15, 4321, 15)]
ref = {}
for ln in open(reft):
    s, mi, v = ln.rstrip('\n').split('\t'); ref[(s, int(mi))] = v
assert len(ref) == len(inputs) == 193536
C = load(cand, 'cand')
lines = []; diffs = {}; exc = 0
for s, mi in inputs:
    try:
        v = C.fee(s, mi)
        v = v if isinstance(v, str) else 'NONSTR:' + repr(v)
    except Exception as e:
        exc += 1; v = 'EXC:' + type(e).__name__
    lines.append('%s\t%d\t%s\n' % (s, mi, v))
    if v != ref[(s, mi)]: diffs[(s, mi)] = v
tab = ''.join(lines).encode()
T = load(teethp, 'teeth') if False else None
# misreading match: recompute variants with the frozen teeth module's fee(start, minutes, v)
src = open(teethp).read().split('\ndays = ')[0]
ns = {}; exec(compile(src, teethp, 'exec'), ns)
variants = ['grace_strict', 'midnight_part', 'blocks_from_start', 'cap_day_only', 'no_day_cap', 'cap_per_calendar_day', 'cap_floor', 'no_long_cap', 'no_early_bird', 'eb_flat']
match = {}
if diffs:
    for v in variants:
        vd = {}
        for s, mi in inputs:
            x = str(ns['fee'](s, mi, v))
            if x != ref[(s, mi)]: vd[(s, mi)] = x
        inter = sum(1 for k in diffs if k in vd and vd[k] == diffs[k])
        match[v] = {'variant_changes': len(vd), 'shared_same_value': inter, 'exact': vd == diffs}
res = {'candidate_sha256': hashlib.sha256(open(cand, 'rb').read()).hexdigest(), 'inputs': len(inputs),
       'differing': len(diffs), 'exceptions': exc, 'table_sha256': hashlib.sha256(tab).hexdigest(),
       'misreading_match': match}
json.dump(res, open(out, 'w'), indent=1, sort_keys=True)
with open(out.replace('.json', '_diffs.tsv'), 'w') as f:
    for (s, mi), v in sorted(diffs.items()): f.write('%s\t%d\t%s\t%s\n' % (s, mi, ref[(s, mi)], v))
print(json.dumps({k: res[k] for k in ('differing', 'exceptions', 'table_sha256')}))
