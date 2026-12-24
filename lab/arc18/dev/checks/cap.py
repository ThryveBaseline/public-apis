"""the learner on the panel whose cross-fits reached the cap of 400 cycles: the same cells with a cap of 1600"""
import sys, os, time
import numpy as np
S = sys.argv[1]; sys.path.insert(0, S + "/arc18reg"); sys.path.insert(1, S + "/audit18b/arc17")
import real18 as R
import fleet18 as F
f, idc, oc, xcs, yc = ("plm__Produc.csv", "state", "year", "pcap+emp+unemp", "gsp"); subj = R.load(os.path.join(S + "/reh6/data/multi", f), idc, oc, xcs, yc); N, keep = R.plan(subj, 3)
for mode, seed in (("spread", 2), ("spread", 3), ("spread", 1), ("shared", 1)):
    Xtr, otr, ytr, Xte, ote, yte, ok = R.fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"]))
    for cyc in (400, 1600):
        F.fit.__defaults__ = (None, False, cyc, F.TOL_LL, None); F.climb.__defaults__ = (cyc, F.TOL_LL, None); t0 = time.time(); p, i = R.run("T18", Xtr, otr, ytr, Xte, ote, seed, {})
        top = sorted(i["evidence"].items(), key=lambda kv: -kv[1])[:3]
        print(f"produc {mode} {seed} cap {cyc}: took {i['kind']}; error {float(np.sqrt(np.nanmean(np.where(ok, p - yte, np.nan) ** 2))):.4f}; evidence {[(k, round(v, 2)) for k, v in top]}; kept cross-fits at the cap {i['cross_fits_at_cap']}; kept from {i['cross_fits_kept_from']}; line moved in {i['line_moved_in_folds']} folds; {time.time() - t0:.0f} s", flush=True)
