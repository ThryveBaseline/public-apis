"""real18.gamm before and after its sums were rewritten as matrix products: the criterion and one step at the same states, and the whole fit.
usage: gamm_eq.py <audit folder>"""
import sys, os, time, importlib.util
import numpy as np
sys.dont_write_bytecode = True
B = sys.argv[1]; sys.path.insert(0, os.path.join(B, "work", "arc18"))
import real18 as R, fleet18 as F
spec = importlib.util.spec_from_file_location("before", os.path.join(B, "work", "before", "real18_before.py")); R0 = importlib.util.module_from_spec(spec); spec.loader.exec_module(R0)
assert R0.F is F
SPEC = {"grunfeld": ("plm__Grunfeld.csv", "firm", "year", "value+capital", "inv"), "gasoline": ("plm__Gasoline.csv", "country", "year", "lincomep+lrpmg+lcarpcap", "lgaspcar")}
class Stop(Exception): pass
def grab(M, args):
    got = {}
    def climb(crit, step, pack, unpack, state, *a, **k):
        got.update(crit=crit, step=step, pack=pack, unpack=unpack, state=state); raise Stop()
    keep = F.climb; F.climb = climb
    try: M.run("GAMM", *args)
    except Stop: pass
    finally: F.climb = keep
    return got
for name, mode, seed in (("grunfeld", "spread", 3), ("gasoline", "spread", 1)):
    f, idc, oc, xcs, yc = SPEC[name]; subj = R.load(os.path.join(B, "data", f), idc, oc, xcs, yc); N, keep = R.plan(subj, len(xcs.split("+"))); Xtr, otr, ytr, Xte, ote, yte, ok = R.fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"])); args = (Xtr, otr, ytr, Xte, ote, seed)
    a, b = grab(R0, args), grab(R, args); g = np.random.default_rng(5); dj = ds = 0.0; st = a["state"]
    for it in range(6):
        (Ja, auxa), (Jb, auxb) = a["crit"](st), b["crit"](st); sa, sb = a["step"](st, auxa), b["step"](st, auxb); dj = max(dj, abs(Ja - Jb) / max(1.0, abs(Ja))); ds = max(ds, float(np.abs(a["pack"](sa) - b["pack"](sb)).max()))
        st = a["unpack"](a["pack"](sa) + (g.normal(0, 0.5, len(a["pack"](sa))) if it % 2 else 0.0))  # along the path, and at perturbed states
    out = []
    for M in (R0, R):
        t0 = time.time(); p, info = M.run("GAMM", *args); out.append((float(np.sqrt(np.nanmean(np.where(ok, p - yte, np.nan) ** 2))), info["steps"], info["start"], time.time() - t0, p))
    print(f"{name} {mode} {seed}: at 6 states, largest relative difference of the criterion {dj:.1e}, of the stepped parameters (log scale) {ds:.1e} | whole fit: error {out[0][0]:.6f} before / {out[1][0]:.6f} after, evaluations {out[0][1]} / {out[1][1]}, start {out[0][2]} / {out[1][2]}, largest difference of a prediction {np.abs(out[0][4] - out[1][4])[ok].max():.1e}, seconds {out[0][3]:.1f} / {out[1][3]:.1f}", flush=True)
