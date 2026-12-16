"""Q3: table of a candidate module over the whole domain, compared with the reference table,
with the difference set matched against each frozen misreading in q3_teeth.py.
Usage: q3_compare.py <candidate.py> <reference_table.tsv> <teeth.py> <out.json>"""
import sys, json, hashlib, importlib.util
cand, reft, teethp, out = sys.argv[1:5]
def load(p, n):
    sp = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
inputs = [(d, i, m, r) for d in range(0, 2000) for i in ('BOOK', 'DVD', 'MAG') for m in ('CHILD', 'ADULT', 'SENIOR') for r in (False, True)]
ref = {}
for ln in open(reft):
    d, i, m, r, v = ln.rstrip('\n').split('\t'); ref[(int(d), i, m, r == '1')] = v
assert len(ref) == len(inputs) == 36000
C = load(cand, 'cand')
lines = []; diffs = {}; exc = 0
for k in inputs:
    try:
        v = C.fine(*k)
        v = str(v) if type(v) is int else 'NONINT:' + repr(v)
    except Exception as x:
        exc += 1; v = 'EXC:' + type(x).__name__
    lines.append('%d\t%s\t%s\t%d\t%s\n' % (k[0], k[1], k[2], int(k[3]), v))
    if v != ref[k]: diffs[k] = v
tab = ''.join(lines).encode()
T = load(teethp, 'teeth')
match = {}
if diffs:
    for vn in T.VARIANTS:
        vd = {}
        for k in inputs:
            x = str(T.fine(*k, vn))
            if x != ref[k]: vd[k] = x
        match[vn] = {'variant_changes': len(vd), 'shared_same_value': sum(1 for k in diffs if vd.get(k) == diffs[k]),
                     'exact': vd == diffs}
res = {'candidate_sha256': hashlib.sha256(open(cand, 'rb').read()).hexdigest(), 'inputs': len(inputs),
       'differing': len(diffs), 'exceptions': exc, 'table_sha256': hashlib.sha256(tab).hexdigest(),
       'misreading_match': match}
json.dump(res, open(out, 'w'), indent=1, sort_keys=True)
with open(out.replace('.json', '_diffs.tsv'), 'w') as f:
    for k, v in sorted(diffs.items()): f.write('%d\t%s\t%s\t%d\t%s\t%s\n' % (k[0], k[1], k[2], int(k[3]), ref[k], v))
print(json.dumps({k: res[k] for k in ('differing', 'exceptions', 'table_sha256')}))
