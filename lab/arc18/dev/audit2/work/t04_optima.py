"""the choice in fleet18.tool: does the evidence depend on where the driver stopped or on which optimum a fit found?
For a cell (inputs as they are, or the control's): the evidence of every kind against the line
  coded    as fleet18.tool computes it (the audit's copy, checked against the tool in t01_replica.py)
  tight    the same rules with every fit driven to a gain under 1e-6 a cycle, twice in a row, cap 3000 cycles
  best     every fold's fit of every kind (the line too) replaced by the highest criterion among the coded fit and four more starts
           (noise at its floor with a large random walk; small noise; smooth drift only; large noise and no drift)
and the fits where one of the four more starts ends more than MODE above the coded fit (an optimum the two starts missed).
usage: t04_optima.py <grunfeld|gasoline> <mode> <seed> <own|control> [polish]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wl import *
which, mode, seed, inp = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]; t0 = time.time()
Xtr, otr, ytr, Xte, ote, yte, ok, keep = cellarrays(which, mode, seed)
if inp == "control":
    Xtr, Xte, who = control(Xtr, Xte, seed)
tx = tool_x(Xtr, ytr, Xte, otr, ote, seed); lm = evidence(tx, ytr); pick, ev = decide(lm, tx["margin"]); k = tx["A"].shape[-1]
tt = tool_x(Xtr, ytr, Xte, otr, ote, seed, fit=lambda *a, **kw: F.fit(*a, cycles=3000, tol=1e-6, **kw)); pick_t, ev_t = decide(evidence(tt, ytr), tt["margin"])
starts = [dict(S=0.3 * np.eye(k), s2=F.FLOOR, ts=[0.1, 1e-6]), dict(S=0.3 * np.eye(k), s2=4e-4, ts=[0.01, 1e-6]), dict(S=0.3 * np.eye(k), s2=0.05, ts=[1e-6, 0.05]), dict(S=2.0 * np.eye(k), s2=0.5, ts=[1e-6, 1e-6])]
bestfit = {}; missed = []
for fi, r in enumerate(tx["rec"]):
    tr, te = r["tr"], r["te"]; G = [g[tr] for g in tx["Gs"]]; Ge = [g[te] for g in tx["Gs"]]
    for name, Z, Ze, Oms in [("line",) + tuple(tx["line"])] + list(tx["cand"][1:]):
        p0 = r["pl"] if name == "line" else r["got"][name]; alts = []
        for s in starts:
            try:
                alts.append(F.fit(Z[tr], Oms, tx["A"][tr], G, ytr[tr], start=s))
            except (np.linalg.LinAlgError, FloatingPointError):
                pass
        pb = max([p0] + alts, key=lambda p: p["J"]); bestfit[(fi, name)] = pb
        if pb["J"] > p0["J"] + F.MODE:
            e0 = float(F.evaluate(p0, Z[te], tx["A"][te], Ge, ytr[te])[0].sum()); e1 = float(F.evaluate(pb, Z[te], tx["A"][te], Ge, ytr[te])[0].sum())
            missed.append(f"fold {fi} {name}: coded J {p0['J']:.2f} (noise {math.sqrt(p0['s2']):.4f}, drift {[round(math.sqrt(t), 3) for t in p0['ts']]}), another start J {pb['J']:.2f} (noise {math.sqrt(pb['s2']):.4f}, drift {[round(math.sqrt(t), 3) for t in pb['ts']]}); evidence of the left-out {e0:.2f} -> {e1:.2f}")
fi_of = {id(r): i for i, r in enumerate(tx["rec"])}
pick_b, ev_b = decide(evidence(tx, ytr, change=lambda name, p, r, Z, Oms: bestfit[(fi_of[id(r)], name)]), tx["margin"])
tag = f"{which} {mode} {seed} {inp}"
print(f"{tag}: margin {tx['margin']:.2f}; coded takes {pick}, tight takes {pick_t}, best-of-six-starts takes {pick_b}; the line moved in {sum(r['moved'] for r in tx['rec'])} folds (coded), {sum(r['moved'] for r in tt['rec'])} (tight)")
for name in ev:
    if name != "line":
        print(f"   {name:<16} coded {ev[name]:+7.2f}   tight {ev_t[name]:+7.2f}   best {ev_b[name]:+7.2f}" + ("   <-- moves by more than 1" if max(abs(ev[name] - ev_t[name]), abs(ev[name] - ev_b[name])) > 1 else ""))
print(f"   fits where another start ends more than {F.MODE} above the coded fit: {len(missed)} of {len(bestfit)}")
for m in missed:
    print("      " + m)
if len(sys.argv) > 5:
    names = sys.argv[5].split(","); steps = 3000
    def pol(name, p, r, Z, Oms):
        if name not in names:
            return p
        return polish(p, Z[r["tr"]], Oms, tx["A"][r["tr"]], [g[r["tr"]] for g in tx["Gs"]], ytr[r["tr"]], steps)[0]
    lp = evidence(tx, ytr, change=pol); pick_p, ev_p = decide({k_: v for k_, v in lp.items() if k_ in names}, tx["margin"]); print(f"   with {steps} plain steps more on every coded fit of {names}: " + ", ".join(f"{n_} {ev_p[n_]:+.2f}" for n_ in names if n_ != "line") + f" -> takes {pick_p}")
print(f"   {time.time() - t0:.0f}s", flush=True)
