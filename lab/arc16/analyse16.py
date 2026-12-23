"""ARC-16 analysis. python3 -s analyse16.py <predictions.npz> <blind folder or -> <classes.json> <analysis.json>

Scored on the second half of every stream, as in the previous experiment. For every stream, window mode, arm and group of
systems (each kind; all; the kinds inside the language; the kinds that add a term):
  in, out   share of test points inside / outside the system's own window predicted within TOL of the clean value
  ll        median over systems of the mean negative log density of fresh noisy observations outside the window
  wad       mean weight on adopted terms
and, between arms, the differences in `out` and `in` with an interval from resampling systems (2,000 draws, 2.5% to 97.5%).
SYM is the better of INV and INV24 in that stream and mode, by `out` over all systems of the second half.
For the learning arms: every search (hypotheses screened, cross-fitted evidence, shuffled twin, adoptions, curves refined,
dropped and named) and, for every kind that adds a term, how well the best learned curve stands for the true term: the
squared correlation of the two functions on the box, and once the library is taken out of both (for a quantity with a
parameter per system: the median over seven values). The curve compared is the bare curve, whether or not it was named.
The classes of the kinds are read from <classes.json>, which was made from the formulas before any prediction."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "arc15"))
import build15 as B  # noqa: E402
import build16 as G  # noqa: E402
import tool15 as T  # noqa: E402

TOL = 0.25
PAIRS = [("LEARN", "BASE"), ("NAME", "BASE"), ("ALL", "BASE"), ("INV", "BASE"), ("INV24", "BASE"), ("SYM", "BASE"), ("GIVEN", "BASE"), ("LNULL", "BASE"),
         ("NAME", "LEARN"), ("LEARN", "SYM"), ("NAME", "SYM"), ("ALL", "SYM"), ("ALL", "NAME"), ("NAME", "GIVEN"), ("INV24", "INV")]
LEARNERS = ["LEARN", "NAME", "ALL", "LNULL"]


def interval(d, rng):
    if len(d) == 0:
        return None
    m = d[rng.integers(0, len(d), (2000, len(d)))].mean(1)
    return [float(d.mean()), float(np.quantile(m, 0.025)), float(np.quantile(m, 0.975))]


def load(path):
    """a predictions file, or (development only) a folder of parts"""
    if os.path.isdir(path):
        out = {}
        for f in sorted(os.listdir(path)):
            if f.endswith(".npz") and ".tmp" not in f:
                z = np.load(os.path.join(path, f))
                for k in z.files:
                    out[f"{f[:-4]}/{k}"] = z[k]
        return out, None
    Z = np.load(path)
    return {k: Z[k] for k in Z.files if k != "meta"}, json.loads(str(Z["meta"]))


def agree(vals, h):
    """squared correlations of rows of vals with h, as they are and with the library taken out of both: on the whole box, then
    on the part of the box that is the shared window (where every training point of the shared mode lies)"""
    out = []; c = lambda v: v - v.mean(-1, keepdims=True)  # noqa: E731
    for Q, sel in ((T._Q, slice(None)), (T._QL, T.INLAB)):
        o = lambda v: c(v) - (c(v) @ Q) @ Q.T  # noqa: E731
        a, b = c(vals[:, sel]), c(h[sel]); ao, bo = o(vals[:, sel]), o(h[sel])
        out += [(a @ b) ** 2 / ((a * a).sum(1) * (b @ b) + 1e-30), (ao @ bo) ** 2 / ((ao * ao).sum(1) * (bo @ bo) + 1e-30)]
    return out


def where(mode):
    """the agreement that says whether a curve was learned right: where the data are (shared window in the shared mode, the box otherwise)"""
    return 3 if mode == "shared" else 1


def main(path, blind, classes, outp, meta=None):
    Z, m = load(path); meta = m or meta; n, M = meta["n"], meta["nte"]; half = np.arange(n) >= n // 2; A = {"meta": meta, "tol": TOL, "classes": json.load(open(classes)), "streams": {}}
    quant = {(q[0], q[1]): q for q in G.quantities(blind, meta["seeds"])}
    for s in meta["streams"]:
        A["streams"][s["name"]] = {}
        for mode in meta["modes"]:
            key = f"{s['name']}_{mode}_"
            if key + "ORC/kind" not in Z:
                continue
            kind = Z[key + "ORC/kind"]; clean = Z[key + "ORC/clean"]; arms = [a for a in G.ARMS if key + a + "/mu" in Z]
            hit = {a: np.abs(Z[key + a + "/mu"] - clean) <= TOL for a in arms}; rng = np.random.default_rng([s["seed"], meta["modes"].index(mode), 7])
            sym = [a for a in ("INV", "INV24") if a in arms]; best_sym = max(sym, key=lambda a: hit[a][half][:, M:].mean()) if sym else None
            if best_sym:
                hit["SYM"] = hit[best_sym]
            groups = {nm: (kind == i) & half for i, nm in enumerate(s["kinds"])}; lang = np.isin(kind, [i for i, c in enumerate(s["cls"]) if c == "language"])
            groups.update({"all": half, "language": lang & half, "missing": ~lang & half}); D = {"groups": {}, "arms": {}, "sym": best_sym}
            for g, sel in groups.items():
                d = {"n": int(sel.sum())}
                if d["n"]:
                    for a in arms:
                        d[a] = {"in": float(hit[a][sel][:, :M].mean()), "out": float(hit[a][sel][:, M:].mean())}
                        if a != "ORC":
                            d[a]["ll"] = float(np.median(-Z[key + a + "/lp"][sel][:, M:].mean(1))); d[a]["wad"] = float(Z[key + a + "/wad"][sel].mean())
                    if best_sym:
                        d["SYM"] = {"in": float(hit["SYM"][sel][:, :M].mean()), "out": float(hit["SYM"][sel][:, M:].mean())}
                    d["diff_out"] = {f"{a}-{b}": interval(hit[a][sel][:, M:].mean(1) - hit[b][sel][:, M:].mean(1), rng) for a, b in PAIRS if a in hit and b in hit}
                    d["diff_in"] = {f"{a}-{b}": interval(hit[a][sel][:, :M].mean(1) - hit[b][sel][:, :M].mean(1), rng) for a, b in PAIRS if a in hit and b in hit}
                D["groups"][g] = d
            for a in ("INV", "INV24", "ALL"):
                if a in arms:
                    log = json.loads(str(Z[key + a + "/log"])); ad = [dict(at=r["at"], kind=x[0], name=x[1], evidence=x[2], twin=x[3], members=x[5]) for r in log for x in r["adopted"]]
                    D["arms"][a] = {"menu_searches": len(log), "menu_adopted": ad, "threshold": float(Z[key + a + "/threshold"]), "menu_search_sec": float(sum(r["sec"] for r in log))}
            for a in LEARNERS:
                if a in arms:
                    llog = json.loads(str(Z[key + a + "/llog"])); terms = json.loads(str(Z[key + a + "/terms"])); d = D["arms"].setdefault(a, {})
                    d.update({"searches": len(llog), "adopted": [dict(at=r["at"], curve=x[0], crossfitted=x[1], twin=x[2], evidence=x[3]) for r in llog for x in r["adopted"]],
                              "dropped": [dict(at=r["at"], curve=x[0], evidence=x[1]) for r in llog for x in r["dropped"]], "named": [dict(at=r["at"], **x) for r in llog for x in r["named"]],
                              "best_unadopted": max([x[1] for r in llog for rr in r["rounds"] for x in rr["crossfitted"][:1] if not any(ad[0].split("(")[-1] == x[0].split("(")[-1] and ad[1] == x[1] for ad in r["adopted"])], default=None),
                              "rounds": [dict(at=r["at"], screen=rr["screen"][:5], crossfitted=rr["crossfitted"][:5], twin=rr["twin"]) for r in llog for rr in r["rounds"]],
                              "learn_sec": float(sum(r["sec"] for r in llog)), "terms": [dict(kind=t["kind"], name=t["name"], learned={k: v for k, v in t["learned"].items() if k not in ("knots", "values")} if "learned" in t else None) for t in terms],
                              "curves": [dict(name=t["name"], knots=t["learned"]["knots"], values=t["learned"]["values"]) for t in terms if "learned" in t]})
            D["right"] = {}; D["sec"] = {a: float(Z[key + a + "/sec"]) for a in arms}
            for kname in s["kinds"]:
                q = quant.get((s["name"], kname)) or (quant.get(("COVER", kname)) if s["name"].startswith("COVER") else None)
                if q is None:
                    continue
                Hs = np.stack([B.blind_raw(q[2], a)(T.REF) for a in B.blind_dials(q[3])]); D["right"][kname] = {}
                for a in ("LEARN", "NAME", "ALL"):
                    if a in arms and len(Z[key + a + "/curvevals"]):
                        vals = Z[key + a + "/curvevals"].astype(np.float64); terms = json.loads(str(Z[key + a + "/terms"])); idx = Z[key + a + "/curveof"]
                        sc = np.stack([np.stack(agree(vals, h)) for h in Hs]); med = np.median(sc, 0); j = int(med[where(mode)].argmax()); t = terms[int(idx[j])]
                        D["right"][kname][a] = {"curve": t["learned"]["curve"], "hypothesis": t["learned"]["hypothesis"], "named": t["learned"]["named"], "formula": t["learned"]["formula"], "box": float(med[0, j]), "box_rem": float(med[1, j]), "win": float(med[2, j]), "win_rem": float(med[3, j]),
                                                 "data_rem": float(med[where(mode), j])}
                for a in ("INV", "INV24", "ALL", "NAME"):
                    if a in arms and len(Z[key + a + "/memvals"]):
                        vals = Z[key + a + "/memvals"].astype(np.float64); names = json.loads(str(Z[key + a + "/memnames"])); sc = np.stack([np.stack(agree(vals, h)) for h in Hs]); med = np.median(sc, 0); j = int(med[1].argmax())
                        D["right"][kname][a + "_member"] = {"member": names[j][1], "box": float(med[0, j]), "box_rem": float(med[1, j]), "win": float(med[2, j]), "win_rem": float(med[3, j])}
            A["streams"][s["name"]][mode] = D
    json.dump(A, open(outp, "w"), indent=1); show(A)
    return A


def show(A):
    cl = {(sn, k): r for sn, d in A["classes"]["table"].items() for k, r in d.items()}
    for sn, modes in A["streams"].items():
        for mode, D in modes.items():
            arms = [a for a in G.ARMS if a in D["groups"]["all"]]
            print(f"\n== {sn} {mode}: hit inside / outside (second half). SYM = {D['sym']}")
            for a in LEARNERS:
                if a in D["arms"] and "searches" in D["arms"][a]:
                    d = D["arms"][a]; print(f"   {a}: adopted {[(x['at'], x['curve'], x['crossfitted'], x['twin']) for x in d['adopted']]}; dropped {[(x['at'], x['curve']) for x in d['dropped']]}; best not adopted {d['best_unadopted']}; held at the end {[t['name'] for t in d['terms']]}; {d['learn_sec']:.0f} s")
            for a in ("INV", "INV24"):
                if a in D["arms"]:
                    print(f"   {a}: adopted {[(x['at'], x['kind'], x['name']) for x in D['arms'][a]['menu_adopted']]}; {D['arms'][a]['menu_search_sec']:.0f} s")
            print(f"   {'group':<28}{'n':>4} | " + " | ".join(f"{a:^11}" for a in arms))
            for g, d in D["groups"].items():
                if d["n"]:
                    c = cl.get((sn, g)) or (cl.get(("COVER", g)) if sn.startswith("COVER") else None); r = D["right"].get(g, {}).get("LEARN"); rn = D["right"].get(g, {}).get("NAME"); rm = D["right"].get(g, {}).get("NAME_member")
                    print(f"   {g[:27]:<28}{d['n']:>4} | " + " | ".join(f"{d[a]['in']:5.3f} {d[a]['out']:5.3f}" for a in arms)
                          + (f" | menu {c['class_menu']}, {c['class_curve']} {c['hypothesis']}, coverage {c['coverage'].get(sn + '_' + mode)}" if c else "")
                          + (f" | LEARN {r['curve']}: where the data are {r['data_rem']:.3f}, whole box {r['box_rem']:.3f} (library out)" if r else "")
                          + (f" | NAME {rn['curve']}" + (f" ~ {rn['formula']}" if rn["named"] else " (not named)") + (f"; its best term {rm['member']} on the whole box {rm['box_rem']:.3f}" if rm else "") if rn else ""))


if __name__ == "__main__":
    main(sys.argv[1], None if sys.argv[2] == "-" else sys.argv[2], sys.argv[3], sys.argv[4])
