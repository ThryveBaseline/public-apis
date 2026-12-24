"""fleet18.climb over a spread of fits: is the criterion it returns lower than what plain steps reach from the same start, run long?
For every fit: (1) the real driver; (2) the audit's logging copy of it (must return the same criterion and count; it records every cycle);
(3) plain steps from the same start, LONG steps; (4) plain steps continued from the driver's returned state, CONT steps.
  short  = (4) - (1): how far the driver stopped under the optimum it was climbing to
  other  = (3) - (4): above 0, the plain steps found a higher optimum than the driver; below 0, the driver's is higher (or the plain run is not done)
Also: cycles whose plain steps lowered the criterion, extrapolations accepted, and accepted extrapolations that set a drift variance to nothing
or took the noise to its floor where the plain steps had not.
usage: t03_climb.py <part 0..3> (four parts, to be run side by side); t03_climb.py sum prints the summary of the parts' files"""
import sys, os, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wl import *
import real17 as R17
LONG, CONT = 6000, 3000; OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)


def climb_log(crit, step, pack, unpack, state, cycles=F.CYCLES, tol=F.TOL_LL):
    """fleet18.climb, line for line, with a record of each cycle"""
    J, aux = crit(state); best = (J, state, aux); evals = 1; low = 0; gain = math.inf; cyc = 0; log = []
    for cyc in range(cycles):
        s1 = step(state, aux); J1, a1 = crit(s1); s2 = step(s1, a1); J2, a2 = crit(s2); evals += 2; new = (J2, s2, a2); ev = dict(J0=J, J1=J1, J2=J2, tried=False, took=False, zeroed=False, floored=False, al=None)
        if J1 > best[0]:
            best = (J1, s1, a1)
        u0, u1, u2 = pack(state), pack(s1), pack(s2); r = u1 - u0; v = u2 - u1 - r; nr, nv = float(np.linalg.norm(r)), float(np.linalg.norm(v))
        if nr > 0 and nr > nv:
            al = -min(nr / max(nv, 1e-300), F.AMAX); sx = unpack(u0 - 2 * al * r + al * al * v); ev.update(tried=True, al=al)
            try:
                Jx, ax = crit(sx); evals += 1; ev["Jx"] = Jx
                if Jx >= J2:
                    new = (Jx, sx, ax); ev.update(took=True, zeroed=any(a == 0.0 and b > 0.0 for a, b in zip(sx[2], s2[2])), floored=bool(sx[1] <= F.FLOOR < s2[1]))
            except (np.linalg.LinAlgError, FloatingPointError):
                ev["Jx"] = None
        gain = new[0] - J; J, state, aux = new; ev["gain"] = gain; log.append(ev)
        if J > best[0]:
            best = new
        low = low + 1 if gain < tol else 0
        if low >= 2:
            break
    return best, evals, gain, bool(cyc + 1 >= cycles and low < 2), log


def one(label, Z, Oms, A, Gs, y, start=None):
    t0 = time.time()
    with Capture() as cap:
        p = F.fit(Z, Oms, A, Gs, y, start=start)
    c = cap.calls[0]; crit, step, pack, unpack, st0 = c["crit"], c["step"], c["pack"], c["unpack"], c["start"]; best, evals, gain, capped, log = climb_log(crit, step, pack, unpack, st0)
    same = bool(best[0] == p["J"] and evals == p["iters"]); bl, hl = plain(crit, step, st0, LONG); bc, hc = plain(crit, step, state_of(p), CONT); u = pack(state_of(p)); rt = unpack(u); u2 = pack(rt)
    rec = dict(label=label, n=int(A.shape[0]), q=int(Z.shape[-1]), J=p["J"], evals=p["iters"], capped=p["capped"], same=same, short=bc[0] - p["J"], other=bl[0] - bc[0], long_minus_driver=bl[0] - p["J"], long_last=hl[-1] - hl[-201], cont_last=hc[-1] - hc[-201],
               cycles=len(log), plain_fell=sum(e["J1"] < e["J0"] - 1e-9 or e["J2"] < e["J1"] - 1e-9 for e in log), worst_fall=min([min(e["J1"] - e["J0"], e["J2"] - e["J1"]) for e in log] + [0.0]), tried=sum(e["tried"] for e in log), took=sum(e["took"] for e in log), zeroed=sum(e["zeroed"] for e in log), floored=sum(e["floored"] for e in log),
               neg_gain=sum(e["gain"] < 0 for e in log), roundtrip=float(np.abs(u2 - u).max()), s2=p["s2"], ts=p["ts"], s2_long=bl[1][1], ts_long=bl[1][2], s2_cont=bc[1][1], ts_cont=bc[1][2], smin=float(np.linalg.eigvalsh(p["S"]).min()), smin_long=float(np.linalg.eigvalsh(bl[1][0]).min()), sec=round(time.time() - t0, 1))
    print(f"{label:<58} n {rec['n']:>3} q {rec['q']:>3} J {rec['J']:>10.4f} evals {rec['evals']:>4} | short {rec['short']:+.4f} other {rec['other']:+.4f} | cycles {rec['cycles']} took {rec['took']}/{rec['tried']} zeroed {rec['zeroed']} floored {rec['floored']} fell {rec['plain_fell']} ({rec['worst_fall']:+.1e}) | noise {math.sqrt(p['s2']):.4f}/{math.sqrt(bl[1][1]):.4f} drift {[round(math.sqrt(t), 4) for t in p['ts']]}/{[round(math.sqrt(t), 4) for t in bl[1][2]]} | {'same as the driver' if same else 'COPY DIFFERS'} {rec['sec']}s", flush=True)
    return rec


def jobs():
    out = []
    for which, cells, names in (("grunfeld", (("shared", 1), ("spread", 1), ("spread", 2), ("spread", 3)), None), ("gasoline", (("shared", 1), ("spread", 3)), ("line", "f(x1)", "f(z2-z3)", "additive"))):
        for mode, seed in cells:
            for ctrl in (False, True):
                if which == "gasoline" and ctrl:
                    continue
                out.append(("panel", which, mode, seed, ctrl, names))
    for item, idc, xc, yc in (("lme4__sleepstudy.csv", "Subject", "Days", "Reaction"), ("agridat__kenward.cattle.csv", "animal", "day", "weight")):
        out.append(("one", item, idc, xc, yc))
    for n in (10, 20, 50):
        for inputs, levels in (("smooth", "normal"), ("level", "outlier")):
            out.append(("null", n, inputs, levels))
    return out


def run(job):
    recs = []
    if job[0] == "panel":
        _, which, mode, seed, ctrl, names = job; Xtr, otr, ytr, Xte, ote, yte, ok, keep = cellarrays(which, mode, seed)
        if ctrl:
            Xtr, Xte, who = control(Xtr, Xte, seed)
        tag = f"{which} {mode} {seed} {'control' if ctrl else 'own'}"
    elif job[0] == "one":
        _, item, idc, xc, yc = job; subj = R17.load(os.path.join(DATA, item), idc, xc, yc); N, keep = R17.plan(subj); Xtr, ytr, Xte, yte, ok, _ = R17.fleet(subj, keep, N, "spread", np.random.default_rng([1, True])); otr, ote = Xtr[..., 0], Xte[..., 0]; names = None; seed = 1; tag = item[:12] + " spread 1"
    else:
        _, n, inputs, levels = job; Xtr, otr, ytr, Xte, ote, yte = null_fleet(np.random.default_rng([n, 3]), n, inputs=inputs, levels=levels); names = ("line", "f(x1)", "f(log(x1/x2))", "additive"); seed = 1; tag = f"null {n} {inputs} {levels}"
    n = len(Xtr); cand, A, Ae, logs = F.kinds(Xtr, Xte); Gs, Ges = F.drift(otr, ote, (1, 2)); fold = np.random.default_rng([seed, 18]).permutation(n) % min(F.FOLDS, n); tr = fold != 0; G = [g[tr] for g in Gs]; pl = None
    for name, Z, Ze, blocks in cand:
        if names is not None and name not in names:
            continue
        Zr, Zer, Oms = F.reduce(Z, Ze, blocks); recs.append(one(f"{tag} | {name} | fold 0, plain start", Zr[tr], Oms, A[tr], G, ytr[tr]))
        if name == "line":
            pl = F.fit(Zr[tr], Oms, A[tr], G, ytr[tr])
        else:
            recs.append(one(f"{tag} | {name} | fold 0, the line's variances", Zr[tr], Oms, A[tr], G, ytr[tr], start=pl))
        if name in ("line", "additive", "f(x1)") and job[0] != "null":
            recs.append(one(f"{tag} | {name} | whole fleet, plain start", Zr, Oms, A, Gs, ytr))
    return recs


if sys.argv[1] == "sum":
    recs = [r for f in sorted(glob.glob(os.path.join(OUT, "t03_part*.json"))) for r in json.load(open(f))]; sh = np.array([r["short"] for r in recs]); ot = np.array([r["other"] for r in recs]); lm = np.array([r["long_minus_driver"] for r in recs])
    print(f"{len(recs)} fits; the audit's copy of the driver returned the driver's own criterion and count in {sum(r['same'] for r in recs)}; at the cap {sum(r['capped'] for r in recs)}")
    print(f"short (plain steps continued {CONT} from the returned state, gain): median {np.median(sh):.4f}, 90% {np.quantile(sh, 0.9):.4f}, max {sh.max():.4f}; above 0.01 in {int((sh > 0.01).sum())}, above 0.1 in {int((sh > 0.1).sum())}, above 0.5 in {int((sh > 0.5).sum())}")
    print(f"plain steps {LONG} from the same start, minus the driver's returned criterion: min {lm.min():+.4f}, median {np.median(lm):+.4f}, max {lm.max():+.4f}; the driver is lower by more than 0.01 in {int((lm > 0.01).sum())}, by more than 0.1 in {int((lm > 0.1).sum())}, by more than 0.5 in {int((lm > 0.5).sum())}; higher by more than 0.5 in {int((lm < -0.5).sum())}")
    print(f"other optimum (plain long minus driver continued): above +0.5 in {int((ot > 0.5).sum())}, below -0.5 in {int((ot < -0.5).sum())}")
    print(f"cycles {sum(r['cycles'] for r in recs)}; extrapolations tried {sum(r['tried'] for r in recs)}, accepted {sum(r['took'] for r in recs)}; accepted ones that set a drift variance to nothing {sum(r['zeroed'] for r in recs)}, that took the noise to its floor {sum(r['floored'] for r in recs)}; cycles with a negative gain {sum(r['neg_gain'] for r in recs)}; cycles where a plain step lowered the criterion {sum(r['plain_fell'] for r in recs)} (worst {min(r['worst_fall'] for r in recs):+.1e}); worst pack/unpack round trip {max(r['roundtrip'] for r in recs):.1e}")
    print("fits still climbing at the end of the long plain run (last 200 steps gained more than 1e-3):", sum(r["long_last"] > 1e-3 for r in recs), "| of the continued run:", sum(r["cont_last"] > 1e-3 for r in recs))
    for key, lab in (("short", "the ten largest shortfalls"), ("long_minus_driver", "the ten fits where the long plain run ends highest above the driver")):
        print(lab + ":")
        for r in sorted(recs, key=lambda r: -r[key])[:10]:
            print(f"   {r['label']:<58} {key} {r[key]:+.4f} other {r['other']:+.4f} evals {r['evals']} zeroed {r['zeroed']} noise {math.sqrt(r['s2']):.4f} / long {math.sqrt(r['s2_long']):.4f} / continued {math.sqrt(r['s2_cont']):.4f} drift {[round(math.sqrt(t), 4) for t in r['ts']]} / {[round(math.sqrt(t), 4) for t in r['ts_long']]} / {[round(math.sqrt(t), 4) for t in r['ts_cont']]}")
    print("fits where an accepted extrapolation set a drift variance to nothing:")
    for r in recs:
        if r["zeroed"]:
            print(f"   {r['label']:<58} long minus driver {r['long_minus_driver']:+.4f} short {r['short']:+.4f} drift {[round(math.sqrt(t), 4) for t in r['ts']]} / long {[round(math.sqrt(t), 4) for t in r['ts_long']]}")
else:
    part = int(sys.argv[1]); js = jobs(); recs = []
    for i, job in enumerate(js):
        if i % 4 == part:
            recs += run(job)
    json.dump(recs, open(os.path.join(OUT, f"t03_part{part}.json"), "w"))
