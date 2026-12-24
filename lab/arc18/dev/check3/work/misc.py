"""(1) which stepped parameter of real18.gamm differs between the two orders of arithmetic; (2) the additive kind alone on Grunfeld spread 1 under the code
of the second audit and under the registered code; (3) planted18's world additive3 and check h again. usage: misc.py <audit folder> <1|2|3>"""
import sys, os, time, math, importlib.util
import numpy as np
sys.dont_write_bytecode = True
B = sys.argv[1]; what = sys.argv[2]
if what == "2":
    for tag, folder in (("code of the second audit", "audit2code"), ("registered code", "arc18")):
        for m in ("real18", "fleet18"): sys.modules.pop(m, None)
        sys.path.insert(0, os.path.join(B, "work", folder)); import real18 as R
        assert os.path.dirname(os.path.abspath(R.__file__)).endswith(folder)
        subj = R.load(os.path.join(B, "data", "plm__Grunfeld.csv"), "firm", "year", "value+capital", "inv"); N, keep = R.plan(subj, 2); Xtr, otr, ytr, Xte, ote, yte, ok = R.fleet(subj, keep, N, "spread", np.random.default_rng([1, True]))
        p, i = R.run("T18a", Xtr, otr, ytr, Xte, ote, 1); print(f"(2) Grunfeld spread 1, T18a, {tag}: error {float(np.sqrt(np.nanmean(np.where(ok, p - yte, np.nan) ** 2))):.4f}, start kept {i['start']}, noise {i['noise']}, drift {i['drift']}"); sys.path.pop(0)
    sys.exit()
sys.path.insert(0, os.path.join(B, "work", "arc18"))
import real18 as R, fleet18 as F
if what == "3":
    import planted18 as P
    h = {}; took = None; t0 = time.time()
    for form in ("ADD", "GAMM", "T18a", "T18"):
        Xtr, otr, ytr, Xte, ote, yte = P.additive3(); p, info = R.run(form, Xtr, otr, ytr, Xte, ote, 1); h[form] = float(np.sqrt(((p - yte) ** 2).mean())); took = info.get("kind")
    print(f"(3) additive3: " + "  ".join(f"{f} {v:.4f}" for f, v in h.items()) + f" | T18 took {took} | GAMM - T18 {h['GAMM'] - h['T18']:.4f} (check h asks for at most 0.03) | log(GAMM / T18) {math.log(h['GAMM'] / h['T18']):+.3f} | {time.time() - t0:.0f} s")
    sys.exit()
spec = importlib.util.spec_from_file_location("before", os.path.join(B, "work", "before", "real18_before.py")); R0 = importlib.util.module_from_spec(spec); spec.loader.exec_module(R0)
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
subj = R.load(os.path.join(B, "data", "plm__Grunfeld.csv"), "firm", "year", "value+capital", "inv"); N, keep = R.plan(subj, 2); Xtr, otr, ytr, Xte, ote, yte, ok = R.fleet(subj, keep, N, "spread", np.random.default_rng([3, True])); args = (Xtr, otr, ytr, Xte, ote, 3)
a, b = grab(R0, args), grab(R, args); st = a["state"]; names = ["S"] * 6 + ["noise", "walk", "smooth drift", "lam1", "lam2"]
for it in range(8):
    (Ja, auxa), (Jb, auxb) = a["crit"](st), b["crit"](st); sa, sb = a["step"](st, auxa), b["step"](st, auxb); d = np.abs(a["pack"](sa) - b["pack"](sb)); j = int(d.argmax())
    Sl, V = auxa[2], auxa[3]; Slp = np.linalg.pinv(Sl); print(f"(1) state {it}: criterion {Ja:.6f} / {Jb:.6f}; largest difference of a stepped log-parameter {d.max():.1e} in {names[j]}; lam at this state {[float(f'{l:.3g}') for l in st[3]]}; largest entry of pinv(Sl) {np.abs(Slp).max():.1e}, of V {np.abs(V).max():.1e}")
    st = sa
