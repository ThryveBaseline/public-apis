"""Q2: table of a candidate module over the whole domain, compared with the reference table,
with the difference set matched against each frozen misreading in q2_teeth.py.
Usage: q2_compare.py <candidate.py> <reference_table.tsv> <teeth.py> <out.json>"""
import sys, json, hashlib, importlib.util
cand, reft, teethp, out = sys.argv[1:5]
def load(p, n):
    sp = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
inputs = [(w, z, e) for w in range(1, 5001) for z in 'ABCD' for e in (False, True)]
ref = {}
for ln in open(reft):
    w, z, e, v = ln.rstrip('\n').split('\t'); ref[(int(w), z, e == '1')] = v
assert len(ref) == len(inputs) == 40000
C = load(cand, 'cand')
lines = []; diffs = {}; exc = 0
for w, z, e in inputs:
    try:
        v = C.charge(w, z, e)
        v = str(v) if type(v) is int else 'NONINT:' + repr(v)
    except Exception as x:
        exc += 1; v = 'EXC:' + type(x).__name__
    lines.append('%d\t%s\t%d\t%s\n' % (w, z, int(e), v))
    if v != ref[(w, z, e)]: diffs[(w, z, e)] = v
tab = ''.join(lines).encode()
T = load(teethp, 'teeth')
match = {}
if diffs:
    for vn in T.VARIANTS:
        vd = {}
        for k in inputs:
            x = str(T.charge(*k, vn))
            if x != ref[k]: vd[k] = x
        match[vn] = {'variant_changes': len(vd), 'shared_same_value': sum(1 for k in diffs if vd.get(k) == diffs[k]),
                     'exact': vd == diffs}
res = {'candidate_sha256': hashlib.sha256(open(cand, 'rb').read()).hexdigest(), 'inputs': len(inputs),
       'differing': len(diffs), 'exceptions': exc, 'table_sha256': hashlib.sha256(tab).hexdigest(),
       'misreading_match': match}
json.dump(res, open(out, 'w'), indent=1, sort_keys=True)
with open(out.replace('.json', '_diffs.tsv'), 'w') as f:
    for (w, z, e), v in sorted(diffs.items()): f.write('%d\t%s\t%d\t%s\t%s\n' % (w, z, int(e), ref[(w, z, e)], v))
print(json.dumps({k: res[k] for k in ('differing', 'exceptions', 'table_sha256')}))
