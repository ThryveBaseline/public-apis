"""the learner's line as coded against the same with the drift's null space kept (a level-and-slope of the subject's own along the order value, spread fitted): development panels"""
import numpy as np, math, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import real18 as R
DATA = os.path.join(HERE, "..", "data")
sets = {"grunfeld": ("plm__Grunfeld.csv", "firm", "year", "value+capital", "inv"), "gasoline": ("plm__Gasoline.csv", "country", "year", "lincomep+lrpmg+lcarpcap", "lgaspcar")}
for which in ("grunfeld", "gasoline"):
    f, idc, oc, xcs, yc = sets[which]; subj = R.load(os.path.join(DATA, f), idc, oc, xcs, yc); d = len(xcs.split("+")); N, keep = R.plan(subj, d); ref = json.load(open(os.path.join(HERE, "out", which + ".json"))); rows = []
    for ci, (mode, seed) in enumerate([("shared", 1), ("spread", 1), ("spread", 2), ("spread", 3)]):
        Xtr, otr, ytr, Xte, ote, yte, ok = R.fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"])); rm = lambda p: float(np.sqrt(np.nanmean(np.where(ok, p - yte, np.nan) ** 2)))
        cand, A, Ae, logs = F.kinds(Xtr, Xte); Gs, Ges = F.drift(otr, ote, (1, 2)); mo, so = otr.mean(), otr.std(); A2 = np.concatenate([A, ((otr - mo) / so)[..., None]], -1); Ae2 = np.concatenate([Ae, ((ote - mo) / so)[..., None]], -1)
        p0 = F.fit(A, [], A, Gs, ytr); p1 = F.fit(A, [], A2, Gs, ytr); r0, r1 = rm(F.evaluate(p0, A, A, Gs, ytr, Ae, Ae, Ges)[1]), rm(F.evaluate(p1, A, A2, Gs, ytr, Ae, Ae2, Ges)[1]); fr = ref["cells"][ci]["forms"]; rows.append((mode, r0, r1))
        print(f"{which} {mode} {seed}: T18l as coded {r0:.3f} (file {fr['T18l']['rmse']:.3f}); with a slope of the subject's own along the order value {r1:.3f} | best classical in the file {min(fr[k]['rmse'] for k in R.CLASSIC):.3f}")
    print(f"{which}: mean over spread cells of log(coded / with slope): {np.mean([math.log(a / b) for m, a, b in rows if m == 'spread']):+.3f}")
