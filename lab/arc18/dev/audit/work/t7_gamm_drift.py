"""GAMM as coded (one-part drift, null space of the drift removed) against: the learner's two-part drift; and a factor-smooth reading
(the drift's null space kept as a random slope in the order value with a fitted spread). Same stopping rule as coded."""
import numpy as np, math, sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glib import *
DATA = os.path.join(HERE, "..", "data")
sets = {"grunfeld": ("plm__Grunfeld.csv", "firm", "year", "value+capital", "inv"), "gasoline": ("plm__Gasoline.csv", "country", "year", "lincomep+lrpmg+lcarpcap", "lgaspcar")}
which = sys.argv[1]; ref = json.load(open(os.path.join(HERE, "out", which + ".json")))
f, idc, oc, xcs, yc = sets[which]; subj = R.load(os.path.join(DATA, f), idc, oc, xcs, yc); d = len(xcs.split("+")); N, keep = R.plan(subj, d); rows = []
for ci, (mode, seed) in enumerate([("shared", 1), ("spread", 1), ("spread", 2), ("spread", 3)]):
    Xtr, otr, ytr, Xte, ote, yte, ok = R.fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"]))
    Z, Ze, _, _ = F.coords(Xtr, Xte); mo, so = float(otr.mean()), float(otr.std()) or 1.0; oz, oze = (otr - mo) / so, (ote - mo) / so
    rm = lambda p: float(np.sqrt(np.nanmean(np.where(ok, p - yte, np.nan) ** 2)))
    t0 = time.time(); m = setup(Z, oz, Ze, oze); pc = grun(m, ytr); m2 = setup(Z, oz, Ze, oze, parts=(1, 2)); p2 = grun(m2, ytr)
    m3 = setup(Z, oz, Ze, oze); m3["A"] = np.concatenate([m3["A"], oz[..., None]], -1); m3["Ae"] = np.concatenate([m3["Ae"], oze[..., None]], -1); p3 = grun(m3, ytr)
    fr = ref["cells"][ci]["forms"]; t18 = fr["T18"]["rmse"]; r = (rm(gpred(m, pc)), rm(gpred(m2, p2)), rm(gpred(m3, p3))); rows.append((mode, t18) + r)
    print(f"{which} {mode} {seed}: T18 {t18:.3f} (took {fr['T18']['info']['kind']}) T18l {fr['T18l']['rmse']:.3f} | GAMM coded {r[0]:.3f} (file {fr['GAMM']['rmse']:.3f}) | GAMM two-part drift {r[1]:.3f} | GAMM with a random slope in the order value {r[2]:.3f} | {time.time() - t0:.0f}s", flush=True)
sp = [r for r in rows if r[0] == "spread"]
for j, lab in ((2, "coded"), (3, "two-part drift"), (4, "random slope in order")):
    print(f"{which}: advantage of T18 over GAMM {lab}, mean over spread cells of log(GAMM/T18): {np.mean([math.log(r[j] / r[1]) for r in sp]):+.3f}")
