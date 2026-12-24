"""GAMM's own held-out error on Produc (the fourth development panel with three inputs, not in dev/checks/knots7) at 5, 6, 7 knots an input.
usage: k_produc.py <audit folder> mode:seed[,mode:seed...]"""
import sys, os, time, json
import numpy as np
sys.dont_write_bytecode = True
B = sys.argv[1]; sys.path.insert(0, os.path.join(B, "work", "arc18"))
import real18 as R
assert os.path.abspath(R.__file__).startswith(os.path.join(os.path.abspath(B), "work", "arc18"))
subj = R.load(os.path.join(B, "data", "plm__Produc.csv"), "state", "year", "pcap+emp+unemp", "gsp"); N, keep = R.plan(subj, 3)
reh = json.load(open(os.path.join(B, "rehearsal_out", "multi", "real", "004_plm__Produc.json")))
for ms in sys.argv[2].split(","):
    mode, seed = ms.split(":"); seed = int(seed)
    Xtr, otr, ytr, Xte, ote, yte, ok = R.fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"]))
    c = [c for c in reh["cells"] if c["mode"] == mode and c["seed"] == seed][0]; t18 = c["forms"]["T18"]["rmse"]; g6 = c["forms"]["GAMM"]["rmse"]
    for k in (5, 6, 7):
        R.GK[3] = k; t0 = time.time(); p, info = R.run("GAMM", Xtr, otr, ytr, Xte, ote, seed); e = float(np.sqrt(np.nanmean(np.where(ok, p - yte, np.nan) ** 2)))
        print(f"produc {mode} {seed}: {len(keep)} subjects N {N} | {k} knots GAMM {e:.4f} ({time.time() - t0:.0f} s, capped {info['capped']}, {info['start']}) | rehearsal GAMM(6) {g6:.4f} T18 {t18:.4f} | log(GAMM_k / T18) {np.log(e / t18):+.3f}", flush=True)
