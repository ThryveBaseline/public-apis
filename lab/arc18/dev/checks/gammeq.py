"""the rival's fit before and after the contractions were rewritten as matrix products: predictions, criterion, steps, time"""
import sys, os, time, importlib.util
import numpy as np
S = sys.argv[1]; sys.path.insert(0, S + "/arc18reg"); sys.path.insert(1, S + "/audit18b/arc17")
import real18 as R
spec = importlib.util.spec_from_file_location("slow", S + "/arc18dev/real18_slow_gamm.py"); R0 = importlib.util.module_from_spec(spec); spec.loader.exec_module(R0)
D = S + "/audit18b/data"; SPEC = {"grunfeld": ("plm__Grunfeld.csv", "firm", "year", "value+capital", "inv"), "gasoline": ("plm__Gasoline.csv", "country", "year", "lincomep+lrpmg+lcarpcap", "lgaspcar")}
for name, mode, seed in [("grunfeld", "spread", 3), ("gasoline", "spread", 1), ("gasoline", "shared", 1)]:
    f, idc, oc, xcs, yc = SPEC[name]; subj = R.load(os.path.join(D, f), idc, oc, xcs, yc); N, keep = R.plan(subj, len(xcs.split("+"))); Xtr, otr, ytr, Xte, ote, yte, ok = R.fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"]))
    out = []
    for M in (R0, R):
        t0 = time.time(); p, info = M.run("GAMM", Xtr, otr, ytr, Xte, ote, seed); out.append((p, info, time.time() - t0))
    (p0, i0, t0), (p1, i1, t1) = out; e = lambda q: float(np.sqrt(np.nanmean(np.where(ok, q - yte, np.nan) ** 2)))
    print(f"{name} {mode} {seed}: error {e(p0):.6f} / {e(p1):.6f}; largest difference of a prediction {np.abs(p0 - p1)[ok].max():.2e}; steps {i0['steps']} / {i1['steps']}; start {i0['start']} / {i1['start']}; smoothing {i0['smoothing']} / {i1['smoothing']}; seconds {t0:.1f} / {t1:.1f}", flush=True)
