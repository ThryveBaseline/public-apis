"""real18.plan with the limit on subjects at 100 (as it now stands) and at 300 (as checked before), on a made-up fleet of
400 subjects of which some are too short and some have an outcome that does not vary. usage: add_maxsubj.py <audit folder>"""
import sys, os
sys.dont_write_bytecode = True
B = sys.argv[1]; sys.path.insert(0, os.path.join(B, "work", "add_code", "arc18"))
import numpy as np
import real18 as R
import real17 as R17
g = np.random.default_rng(0); subj = {}
for k in range(400):
    n = 4 if k % 7 == 0 and k < 420 and len([1 for j in range(k) if j % 7 == 0]) < 60 else 12; v = np.column_stack([np.arange(n), g.normal(size=(n, 2)), g.normal(size=n)])
    if k % 10 == 3 and sum(1 for j in range(k) if j % 10 == 3) < 40:
        v[:, -1] = 1.0
    subj[f"s{k:03d}"] = v
ok = {k for k, v in subj.items() if len(v) >= 7 and np.ptp(v[:, -1]) > 0}
print(f"MAXSUBJ in the file: {R.MAXSUBJ}; in the frozen ARC-17 harness that part A uses: {R17.MAXSUBJ}")
N1, k100 = R.plan(subj, 2); again = R.plan(dict(reversed(list(subj.items()))), 2)[1]; R.MAXSUBJ = 300; N3, k300 = R.plan(subj, 2); R.MAXSUBJ = 100
print(f"subjects read {len(subj)}, of which meet the two conditions {len(ok)}; N {N1} with either limit: {N1 == N3}")
print(f"kept at 100: {len(k100)}, all of them meet the conditions: {set(k100) <= ok}; kept at 300: {len(k300)}; the 100 are among the 300: {set(k100) <= set(k300)}")
print(f"the same 100 when the rows of the file come in the reverse order: {again == k100}; the 100 are the first 100 of the seeded shuffle of the sorted names that meet the conditions: {sorted(np.random.default_rng(18).permutation(sorted(ok))[:100].tolist()) == k100}")
short = {k: v for k, v in subj.items() if k in list(sorted(ok))[:100]}; print(f"a fleet of exactly 100 that qualify is kept whole, no draw: {R.plan(short, 2)[1] == sorted(short)}")
