"""the second check's cells with the changed learner: control and own inputs on two development panels; both evidences"""
import sys, os, json, time
import numpy as np
A18 = sys.argv[1]; sys.path.insert(0, A18); sys.path.insert(1, sys.argv[2])
import real18 as R, fleet18 as F
D = sys.argv[3]
SPEC = {"grunfeld": ("plm__Grunfeld.csv", "firm", "year", "value+capital", "inv"), "gasoline": ("plm__Gasoline.csv", "country", "year", "lincomep+lrpmg+lcarpcap", "lgaspcar")}
for name, mode, seed in [("grunfeld", "spread", 3), ("grunfeld", "shared", 6), ("grunfeld", "spread", 2), ("grunfeld", "spread", 1), ("gasoline", "spread", 1), ("gasoline", "spread", 3)]:
    f, idc, oc, xcs, yc = SPEC[name]; subj = R.load(os.path.join(D, f), idc, oc, xcs, yc); N, keep = R.plan(subj, len(xcs.split("+"))); Xtr, otr, ytr, Xte, ote, yte, ok = R.fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"]))
    for form in ("T18", "T18n"):
        t0 = time.time(); memo = {}; (p, i), (pf, jf) = [R.run(g, Xtr, otr, ytr, Xte, ote, seed, memo) for g in (form, form.replace("T18", "T18f"))]
        b = max((v, k) for k, v in i["evidence"].items() if k != "line"); bf = max((v, k) for k, v in i["evidence_level_free"].items() if k != "line")
        e = lambda q: float(np.sqrt(np.nanmean(np.where(ok, q - yte, np.nan) ** 2)))
        print(f"{name} {mode} {seed} {form}: took {i['kind']} (best {b[1]} {b[0]:+.2f}, margin {i['margin']}) rmse {e(p):.3f} | level-free took {jf['kind']} (best {bf[1]} {bf[0]:+.2f}) rmse {e(pf):.3f} | kept from {i['cross_fits_kept_from']} moved {i['line_moved_in_folds']} cap {i['cross_fits_at_cap']} final start {i['start']} | {time.time() - t0:.0f}s", flush=True)
