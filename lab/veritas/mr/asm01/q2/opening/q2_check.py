"""Q2: build the reference table from two references and check them against each other and the hand examples.
Usage: q2_check.py ref_a.py ref_b.py HAND_EXAMPLES.tsv out_table.tsv"""
import sys, json, hashlib, importlib.util
def load(p, n):
    sp = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
A, B = load(sys.argv[1], 'ra'), load(sys.argv[2], 'rb')
inputs = [(w, z, e) for w in range(1, 5001) for z in 'ABCD' for e in (False, True)]
assert len(inputs) == 40000
lines = []; differ = 0; vals = set()
for w, z, e in inputs:
    a, b = A.charge(w, z, e), B.charge(w, z, e)
    assert type(a) is int and type(b) is int
    if a != b: differ += 1
    vals.add(a); lines.append('%d\t%s\t%d\t%d\n' % (w, z, int(e), a))
hand = [l.rstrip('\n').split('\t') for l in open(sys.argv[3]) if l.strip() and not l.startswith('#')]
hm = sum(1 for w, z, e, x, _ in hand for R in (A, B) if R.charge(int(w), z, e == '1') != int(x))
tab = ''.join(lines).encode(); open(sys.argv[4], 'wb').write(tab)
print(json.dumps({'inputs': len(inputs), 'A_vs_B_differ': differ, 'hand_examples': len(hand), 'hand_mismatch': hm,
                  'table_sha256': hashlib.sha256(tab).hexdigest(), 'distinct_outputs': len(vals)}))
