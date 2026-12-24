"""the learner as coded against the same model in full rank (redundant directions removed), same starting values and stopping rule"""
import numpy as np, math, sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib2 import *
import real18 as R
DATA = os.path.join(HERE, "..", "data")
sets = {"grunfeld": ("plm__Grunfeld.csv", "firm", "year", "value+capital", "inv"), "gasoline": ("plm__Gasoline.csv", "country", "year", "lincomep+lrpmg+lcarpcap", "lgaspcar")}
which = sys.argv[1]; forms = sys.argv[2].split(","); cells = [("shared", 1), ("spread", 1), ("spread", 2), ("spread", 3)]
ref = json.load(open(os.path.join(HERE, "out", which + ".json"))); f, idc, oc, xcs, yc = sets[which]; subj = R.load(os.path.join(DATA, f), idc, oc, xcs, yc); d = len(xcs.split("+")); N, keep = R.plan(subj, d)
for ci, (mode, seed) in enumerate(cells):
    for form in forms:
        Xtr, otr, ytr, Xte, ote, yte, ok = R.fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"])); t0 = time.time()
        if form == "T18n":
            g = np.random.default_rng([seed, 181]); who = g.permutation(len(Xtr)); perm = np.argsort(g.random(Xtr.shape[:2]), 1); Xtr = np.take_along_axis(Xtr[who], perm[:, :, None], 1); Xte = Xte[who]
        kw = {"T18": {}, "T18n": {}, "T18a": {"only": "additive"}}[form]; p, info = tool2(Xtr, ytr, Xte, otr, ote, seed, **kw); rm = float(np.sqrt(np.nanmean(np.where(ok, p - yte, np.nan) ** 2))); fr = ref["cells"][ci]["forms"][form]
        dif = {k: round(info["evidence"][k] - fr["info"]["evidence"][k], 2) for k in info["evidence"]}; big = {k: v for k, v in dif.items() if abs(v) >= 0.5}; drops = sum(g_ < 0 for v in info["fold_fits"].values() for _, g_ in v)
        print(f"{which} {mode} {seed} {form}: coded took {fr['info']['kind']} rmse {fr['rmse']:.4f} | full rank took {info['kind']} rmse {rm:.4f} | directions removed {({k: v for k, v in info['dropped'].items() if v})} | evidence, full rank minus coded, where 0.5 or more apart: {big} | full-rank evidence {info['evidence']} | fold fits stopped on a decrease: {drops} | {time.time() - t0:.0f}s", flush=True)
