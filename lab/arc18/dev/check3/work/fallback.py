"""the record fleet18.both writes when the control's evidence takes a curve and the whole-fleet fit of that curve fails (the failure is forced here).
usage: fallback.py <audit folder>"""
import sys, os
import numpy as np
sys.dont_write_bytecode = True
B = sys.argv[1]; sys.path.insert(0, os.path.join(B, "work", "arc18"))
import real18 as R, fleet18 as F
subj = R.load(os.path.join(B, "data", "plm__Grunfeld.csv"), "firm", "year", "value+capital", "inv"); N, keep = R.plan(subj, 2); Xtr, otr, ytr, Xte, ote, yte, ok = R.fleet(subj, keep, N, "shared", np.random.default_rng([6, False]))
p, i = R.run("T18n", Xtr, otr, ytr, Xte, ote, 6); print(f"as registered: kind {i['kind']}, kind_by_evidence {i['kind_by_evidence']}, best evidence {max(v for k, v in i['evidence'].items() if k != 'line'):+.2f}, margin {i['margin']}, failed {i['failed']}")
fit0 = F.fit
def fit(Z, Oms, *a, **k):
    if len(Z) == len(Xtr) and len(Oms): raise FloatingPointError("forced")
    return fit0(Z, Oms, *a, **k)
F.fit = fit; p, i = R.run("T18n", Xtr, otr, ytr, Xte, ote, 6); print(f"whole-fleet fit of a curve forced to fail: kind {i['kind']}, kind_by_evidence {i['kind_by_evidence']}, failed {i['failed']} -> analyse18 counts this cell as: {'kept the line' if i['kind'] == 'line' else 'left the line'}")
