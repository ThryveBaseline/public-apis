"""ARC-15 analysis. python3 -s analyse15.py <predictions.npz> <blind folder or -> <analysis.json>

Scored on the second half of every stream. For every stream, window mode, arm and group of systems (each kind; all
kinds; the kinds inside the language; the kinds that miss a term):
  in, out   share of test points inside / outside the system's own window predicted within TOL of the clean value
  ll        median over systems of the mean negative log density of fresh noisy observations outside the window
  wad       mean weight on adopted classes
and, between arms, the difference in `out` with an interval from resampling systems (2,000 draws, 2.5% to 97.5%).
For INV and NULL: every search (best hypothesis, its evidence, the best shuffled twin on the short list) and every
adoption. For INV and every kind that misses a term: how well the best adopted member stands for the true term, as the
squared correlation of the two functions (so up to scale and offset) on the box and in the shared window; and the same
once the library is taken out of both. The best member is the one with the highest correlation on the box.
For the blind quantities: a class computed here from each formula alone, with no prediction involved (see `reach`)."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build15 as B  # noqa: E402
import tool15 as T  # noqa: E402

TOL = 0.25
PAIRS = [("INV", "BASE"), ("BIG", "BASE"), ("GIVEN", "BASE"), ("INV", "GIVEN"), ("NULL", "BASE")]
REACH = {"language": 0.99, "hi": 0.99, "lo": 0.95}  # PREREG.md section 4


def candidates(fams):
    """every member of every family on the finer grid of its dial: names, family index, and the members as unit rows on the box"""
    names, fid, rows = [], [], []
    for fi, fam in enumerate(fams):
        for _, nm, g in T.fine_all(fam):
            names.append(nm); fid.append(fi); rows.append(g(T.REF))
    V = np.stack(rows)
    return names, np.array(fid), B.unit(V).astype(np.float32), B.remainders(V, T._Q, slice(None))[0].astype(np.float32)


def reach(fn, dial, fams, cand):
    """from the formula alone, on the box, as squared correlations of functions:
    language   the best single library feature
    term       the best single candidate, at its worst over the dial values of the quantity
    family     the best family with a member for each dial value, at its worst over them (quantities with a dial per system only)"""
    names, fid, U = cand[:3]; ds = B.blind_dials(dial); H = np.stack([B.blind_raw(fn, a)(T.REF) for a in ds]); u = B.unit(H).astype(np.float32)
    G = (u @ U.T) ** 2; term = G.min(0); it = int(term.argmax()); F = len(fams); fam = np.zeros((len(ds), F))
    for f in range(F):
        fam[:, f] = G[:, fid == f].max(1)
    fm = fam.min(0); jf = int(fm.argmax()); L = B.unit(np.stack([f(T.REF) for _, f in T.LIB])); lang = ((u @ L.T) ** 2).min(0)
    rem = float((((B.remainders(H, T._Q, slice(None))[0] @ cand[3].T) ** 2).min(0)).max())  # descriptive only: not used for the class
    out = {"language": float(lang.max()), "library_share": float(B.remainders(H, T._Q, slice(None))[1].mean()), "term_library_out": rem, "term": float(term[it]), "term_member": names[it], "family": float(fm[jf]),
           "family_name": fams[jf]["name"], "ranged": isinstance(dial, (tuple, list))}
    best = max(out["term"], out["family"] if out["ranged"] else 0.0)
    out["class"] = ("language" if out["language"] >= REACH["language"] else "term" if out["term"] >= REACH["hi"] else "family" if out["ranged"] and out["family"] >= REACH["hi"]
                    else "near" if best >= REACH["lo"] else "beyond")
    return out


def witness(raws, vals, names, classes):
    """for each draw of a kind's true term: the adopted member that stands best for it on the box, and the kind of class that holds it"""
    out = []
    if len(vals):
        Ub, Uw = B.unit(vals.astype(np.float64)), B.unit(vals.astype(np.float64), T.INLAB); Rb, Rw = B.remainders(vals.astype(np.float64), T._Q, slice(None))[0], B.remainders(vals.astype(np.float64), T._QL, T.INLAB)[0]
        for raw in raws:
            h = raw(T.REF)[None]; cb = (Ub @ B.unit(h)[0]) ** 2; j = int(cb.argmax())
            out.append({"member": names[j][1], "held_by": classes[names[j][0]]["kind"], "family": classes[names[j][0]]["name"], "box": float(cb[j]), "window": float((Uw[j] @ B.unit(h, T.INLAB)[0]) ** 2), "box_rem": float((Rb[j] @ B.remainders(h, T._Q, slice(None))[0][0]) ** 2),
                        "window_rem": float((Rw[j] @ B.remainders(h, T._QL, T.INLAB)[0][0]) ** 2), "best_window": float(((Uw @ B.unit(h, T.INLAB)[0]) ** 2).max())})
    return out


def interval(d, rng):
    """mean of a per-system difference with a resampling interval"""
    if len(d) == 0:
        return None
    m = d[rng.integers(0, len(d), (2000, len(d)))].mean(1)
    return [float(d.mean()), float(np.quantile(m, 0.025)), float(np.quantile(m, 0.975))]


def main(path, blind, outp):
    Z = np.load(path); meta = json.loads(str(Z["meta"])); n, M = meta["n"], meta["nte"]; half = np.arange(n) >= n // 2; A = {"meta": meta, "tol": TOL, "reach": REACH, "streams": {}}
    fams, _ = T.build(); kinds = {st[0]: st for st in B.streams(fams, blind, meta["seeds"])}
    for s in meta["streams"]:
        A["streams"][s["name"]] = {}
        for mode in meta["modes"]:
            key = f"{s['name']}_{mode}_"; kind = Z[key + "ORC/kind"]; clean = Z[key + "ORC/clean"]; arms = [a for a in B.ARMS + ["ORC"] if key + a + "/mu" in Z.files]
            hit = {a: np.abs(Z[key + a + "/mu"] - clean) <= TOL for a in arms}; rng = np.random.default_rng([s["seed"], meta["modes"].index(mode), 7])
            groups = {nm: (kind == i) & half for i, nm in enumerate(s["kinds"])}; lang = np.isin(kind, [i for i, c in enumerate(s["cls"]) if c == "language"])
            groups.update({"all": half, "language": lang & half, "missing": ~lang & half}); D = {"groups": {}, "arms": {}}
            for g, sel in groups.items():
                d = {"n": int(sel.sum())}
                if d["n"]:
                    for a in arms:
                        d[a] = {"in": float(hit[a][sel][:, :M].mean()), "out": float(hit[a][sel][:, M:].mean())}
                        if a != "ORC":
                            d[a]["ll"] = float(np.median(-Z[key + a + "/lp"][sel][:, M:].mean(1))); d[a]["wad"] = float(Z[key + a + "/wad"][sel].mean())
                    d["diff_out"] = {f"{a}-{b}": interval(hit[a][sel][:, M:].mean(1) - hit[b][sel][:, M:].mean(1), rng) for a, b in PAIRS if a in arms and b in arms}
                    d["diff_in"] = {f"{a}-{b}": interval(hit[a][sel][:, :M].mean(1) - hit[b][sel][:, :M].mean(1), rng) for a, b in PAIRS[:1] if a in arms and b in arms}
                D["groups"][g] = d
            for a in ("INV", "NULL"):
                if a in arms:
                    log = json.loads(str(Z[key + a + "/log"])); ad = [dict(at=r["at"], kind=x[0], name=x[1], evidence=x[2], twin=x[3], members=x[5]) for r in log for x in r["adopted"]]
                    D["arms"][a] = {"searches": len(log), "adopted": ad, "best": [dict(at=r["at"], kind=r["best"][0], name=r["best"][1], evidence=r["best"][2], twin=r["best"][3]) for r in log if r["best"]],
                                    "threshold": float(Z[key + a + "/threshold"]), "classes": json.loads(str(Z[key + a + "/terms"])), "search_sec": float(sum(r["sec"] for r in log))}
            D["right"] = {}; D["sec"] = {a: float(Z[key + a + "/sec"]) for a in arms}
            for k in kinds[s["name"]][1]:
                if k["maker"] is not None and "INV" in arms:
                    rr = np.random.default_rng([s["seed"], 99]); D["right"][k["name"]] = witness([k["maker"](rr) for _ in range(5 if k["cls"] in ("family", "blind") else 1)], Z[key + "INV/memvals"], json.loads(str(Z[key + "INV/memnames"])), json.loads(str(Z[key + "INV/terms"])))
            A["streams"][s["name"]][mode] = D
    if blind is not None:
        cand = candidates(fams); kept, dropped = B.vet_blind(B.load_blind(blind)); A["blind"] = {"candidates": len(cand[0]), "dropped": [k[0] for k in dropped], "kept": {}}
        assert [k[0] for k in kept] == meta["blind_kept"], "the blind folder is not the one the predictions were made on"
        for nm, fn, dial in kept:
            A["blind"]["kept"][nm] = reach(fn, dial, fams, cand)
    json.dump(A, open(outp, "w"), indent=1)
    for sn, modes in A["streams"].items():
        for mode, D in modes.items():
            arms = [a for a in B.ARMS + ["ORC"] if a in D["groups"]["all"]]
            print(f"\n== {sn} {mode}: hit inside / outside; then median log loss outside" + "".join(f"\n   {a}: {len(D['arms'][a]['adopted'])} adopted in {D['arms'][a]['searches']} searches "
                  + str([(x['at'], x['kind'], x['name'], x['evidence'], x['twin']) for x in D['arms'][a]['adopted']]) + f"; best otherwise {max([b['evidence'] for b in D['arms'][a]['best'] if not any(x['at'] == b['at'] for x in D['arms'][a]['adopted'])], default=float('nan'))}" for a in D["arms"]))
            print(f"   {'group':<32}{'n':>4} | " + " | ".join(f"{a:^13}" for a in arms) + " | " + " ".join(f"{a:>6}" for a in arms if a != "ORC") + " | INV-BASE outside")
            for g, d in D["groups"].items():
                if d["n"]:
                    iv = d["diff_out"].get("INV-BASE"); r = D["right"].get(g)
                    print(f"   {g[:31]:<32}{d['n']:>4} | " + " | ".join(f"{d[a]['in']:6.3f} {d[a]['out']:6.3f}" for a in arms) + " | " + " ".join(f"{d[a]['ll']:6.2f}" for a in arms if a != "ORC")
                          + (f" | {iv[0]:+.3f} [{iv[1]:+.3f}, {iv[2]:+.3f}]" if iv else "") + (f"  best member {r[0]['member']}: box {min(x['box'] for x in r):.3f}, window {min(x['window'] for x in r):.3f}; library out: {min(x['box_rem'] for x in r):.3f}, {min(x['window_rem'] for x in r):.3f}" if r else ""))
    if blind is not None:
        print("\n== blind quantities, class from the formula alone")
        for nm, r in A["blind"]["kept"].items():
            print(f"   {nm:<30}{r['class']:<9} language {r['language']:.3f}  library leaves {r['library_share']:.2f}  term {r['term']:.3f} ({r['term_member']}; library out {r['term_library_out']:.3f})" + (f"  family {r['family']:.3f} ({r['family_name']})" if r["ranged"] else ""))
        print("   dropped:", A["blind"]["dropped"])


if __name__ == "__main__":
    main(sys.argv[1], None if sys.argv[2] == "-" else sys.argv[2], sys.argv[3])
