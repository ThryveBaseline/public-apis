import sys, hashlib, importlib.util, json
def load(p, n):
    sp = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
A = load(sys.argv[1], 'A'); B = load(sys.argv[2], 'B'); hand = sys.argv[3]; out = sys.argv[4]
days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
starts = ['%s %02d:%02d' % (d, h, m) for d in days for h in range(24) for m in (0, 15, 30, 45)]
mins = list(range(15, 4321, 15))
assert len(starts) == 672 and len(mins) == 288
lines = []; diff = 0; vals = {}
for s in starts:
    for mi in mins:
        a = A.fee(s, mi); b = B.fee(s, mi)
        if a != b: diff += 1
        lines.append('%s\t%d\t%s\n' % (s, mi, a))
        vals[a] = vals.get(a, 0) + 1
tab = ''.join(lines).encode()
open(out, 'wb').write(tab)
hb = 0; hn = 0
for ln in open(hand):
    if ln.startswith('#') or not ln.strip(): continue
    s, mi, exp, why = ln.rstrip('\n').split('\t'); hn += 1
    if A.fee(s, int(mi)) != exp or B.fee(s, int(mi)) != exp:
        hb += 1; print('HAND MISMATCH', s, mi, exp, A.fee(s, int(mi)), B.fee(s, int(mi)), why)
print(json.dumps({'inputs': len(lines), 'A_vs_B_differ': diff, 'hand_examples': hn, 'hand_mismatch': hb,
                  'table_sha256': hashlib.sha256(tab).hexdigest(), 'distinct_outputs': len(vals)}))
