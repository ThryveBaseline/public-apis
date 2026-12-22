"""ARC-13 analysis. python3 -s analyse13.py <predictions.npz> <out.json> [positions.npz]

Tools (accuracy from the tool's own prediction; log loss with 5% uniform mixed in):
  LADDER  ARC-12's ladder     MEM  with memory     MEMABS  with memory and abstraction     FULL  with tables too
Systems, for each model seed:
  G12, G13    the frozen tool model fed by LADDER, by FULL          P  the plain model
  G12P, G13P  each weighed against P by the evidence in the problem, restarted at every growth of its tool
              (for G13P also where the tables take or lose charge)
ORC is the exact oracle of the stream's mixture where that is defined.
Accuracy is over positions 3 to 23; log loss over all positions. "Sightings" of a law counts the earlier
sequences of the stream that follow the same law."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("ARC13_ARC12") or os.path.join(HERE, "..", "arc12"))
import analyse12 as A  # noqa: E402

BINS = ((0, 0), (1, 1), (2, 2), (3, 5), (6, 10), (11, 20), (21, 50), (51, 100), (101, 10 ** 9))
TOOLS = ("LADDER", "MEM", "MEMABS", "FULL")
SYS = ("G12", "G13", "P", "G12P", "G13P")


def earlier(v):
    seen = {}; e = np.zeros(len(v), int)
    for i, k in enumerate(v):
        e[i] = seen.get(int(k), 0); seen[int(k)] = e[i] + 1
    return e


def cell(ok, loss, m):
    """[accuracy at positions 3..23, log loss, sequences] over the sequences of mask m."""
    return [float(ok[m][:, 3:].mean()), float(loss[m].mean()), int(m.sum())] if m.any() else None


def pos(ok, m):
    """[accuracy, positions] over a mask of positions."""
    return [float(ok[m].mean()), int(m.sum())] if m.any() else None


def main(path, outp, posp=None):
    Z = np.load(path); meta = json.loads(str(Z["meta"])); names = meta["names"]; cls = {v["kind"]: v["class"] for v in meta["classes"].values()}
    res = {"meta": meta, "bins": [list(b) for b in BINS], "streams": {}}; keep = {}
    for sn, sm in meta["streams"].items():
        g = lambda key: Z[f"{sn}/{key}"]
        xs = g("xs").astype(int); obs = g("obs"); kind = g("kind").astype(int); inst = g("inst"); N = len(xs); idx = np.arange(N)
        e_law = earlier(inst); e_kind = earlier(kind); kcls = np.array([cls[int(k)] for k in kind])
        when = {"all": np.ones(N, bool), "first": idx < N // 2, "second": idx >= N // 2, "last": idx >= 3 * N // 4}
        masks = dict(when)
        for q in np.unique(kind):
            for w in ("second", "last"):
                masks[f"kind/{names[str(int(q))]}/{w}"] = (kind == q) & when[w]
        for c in sorted(set(kcls)):
            for w in ("all", "second", "last"):
                masks[f"class/{c}/{w}"] = (kcls == c) & when[w]
        P = {n: g(f"p_{n}").astype(float) for n in TOOLS}; has = sm["has_oracle"]
        if has:
            P["ORC"] = g("orc").astype(float)
        ok = {n: p.argmax(-1) == xs for n, p in P.items()}
        loss = {n: A.nll(p if n == "ORC" else 0.95 * p + 0.05 / 7, xs) for n, p in P.items()}
        tabled = g("tabled_FULL"); known = g("known_FULL"); rung = g("rung").astype(int); rungF = g("rung_FULL").astype(int)
        r = {"N": N, "kinds": [names[str(int(q))] for q in np.unique(kind)], "class_of": {names[str(int(q))]: cls[int(q)] for q in np.unique(kind)},
             "tools": {n: {mn: cell(ok[n], loss[n], m) for mn, m in masks.items()} for n in P}, "seeds": {},
             "share": {"tabled": float(tabled.mean()), "known": float(known.mean()), "known_MEMABS": float(g("known_MEMABS").mean()),
                       "rung2plus": [float((rung >= 2).mean()), float((rungF >= 2).mean())], "spent": [float(g("spent").mean()), float(g("spent_FULL").mean())],
                       "tabled_by_class": {c: float(tabled[(kcls == c) & when["last"]].mean()) for c in sorted(set(kcls)) if ((kcls == c) & when["last"]).any()}},
             "steps": {"LADDER": sm["ladder_steps"], **{n: [float(g(f"steps_{n}")[when["first"]].sum()), float(g(f"steps_{n}")[when["second"]].sum())] for n in TOOLS[1:]}},
             "curve_law": {}, "curve_kind_first": {}, "where": {}}
        for c in sorted(set(kcls)):                          # by sightings of the same law
            r["curve_law"][c] = {n: [cell(ok[n], loss[n], (kcls == c) & (e_law >= lo) & (e_law <= hi)) for lo, hi in BINS] for n in P}
        fam = np.isin(kind, [k for k in np.unique(kind) if meta["classes"].get(names[str(int(k))], {}).get("class") == "language" and meta["classes"][names[str(int(k))]].get("distinct_laws", 0) > 6])
        r["curve_kind_first"] = {n: [cell(ok[n], loss[n], fam & (e_law == 0) & (e_kind >= lo) & (e_kind <= hi)) for lo, hi in BINS] for n in P}
        for wn, wm in (("tabled", tabled), ("known", known), ("grown", (rungF >= 1) & ~tabled), ("rest", ~tabled & ~known & (rungF == 0))):
            r["where"][wn] = {n: pos(ok[n], wm) for n in P}
        if sn == "SHIFT":
            new = np.isin(kind, [9, 11, 14]); j = idx - N // 2
            win = {"0-99": (j >= 0) & (j < 100), "100-249": (j >= 100) & (j < 250), "250-499": (j >= 250) & (j < 500), "500+": j >= 500}
            r["after_switch"] = {n: {wn: cell(ok[n], loss[n], new & wm) for wn, wm in win.items()} for n in P}
            old = np.isin(kind, [8, 10, 12]); r["before_switch_second_quarter"] = {n: cell(ok[n], loss[n], old & (idx >= N // 4) & (idx < N // 2)) for n in P}
        keep[sn] = {"ok_" + n: ok[n] for n in P}
        for k in range(3):
            Q = {"G12": g(f"p_G12_s{k}").astype(float), "G13": g(f"p_G13_s{k}").astype(float), "P": g(f"p_P_s{k}").astype(float)}
            Q["G12P"], _ = A.mixture([Q["G12"], Q["P"]], xs, obs, A.starts(rung))
            Q["G13P"], w = A.mixture([Q["G13"], Q["P"]], xs, obs, A.starts(rungF + 10 * tabled))
            oks = {n: p.argmax(-1) == xs for n, p in Q.items()}; ls = {n: A.nll(p, xs) for n, p in Q.items()}
            d = {n: {mn: cell(oks[n], ls[n], m) for mn, m in masks.items()} for n in Q}
            d["where"] = {wn: {n: pos(oks[n], wm) for n in Q} for wn, wm in (("tabled", tabled), ("known", known), ("grown", (rungF >= 1) & ~tabled))}
            d["curve_law"] = {c: {n: [cell(oks[n], ls[n], (kcls == c) & (e_law >= lo) & (e_law <= hi)) for lo, hi in BINS] for n in ("G12", "G13", "G12P", "G13P")} for c in sorted(set(kcls))}
            d["weight_on_G13"] = {"tabled": float(w[0][tabled].mean()) if tabled.any() else None, "known": float(w[0][known].mean()) if known.any() else None}
            if sn == "SHIFT":
                d["after_switch"] = {n: {wn: cell(oks[n], ls[n], new & wm) for wn, wm in win.items()} for n in Q}
            r["seeds"][str(k)] = d
            if k == 0:
                keep[sn].update({"ok_" + n: oks[n] for n in Q})
        keep[sn].update(kind=kind.astype(np.int16), inst=inst, obs=obs, tabled=tabled, known=known, rung=rung.astype(np.int8), rung_FULL=rungF.astype(np.int8))
        res["streams"][sn] = r; print(sn, flush=True)
    json.dump(res, open(outp, "w"))
    if posp:
        np.savez_compressed(posp, **{f"{sn}/{k}": v for sn, d in keep.items() for k, v in d.items()})


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
