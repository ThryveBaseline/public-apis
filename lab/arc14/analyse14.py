"""ARC-14 analysis. python3 -s analyse14.py <predictions.npz> <out.json>

Tools (accuracy from the tool's own prediction; log loss with 5% uniform mixed in):
  FULL  ARC-13's tool     INV  the inventing tool     NULL  the inventing tool with shuffled candidates
Systems, for each model seed:
  G13, G14    the frozen tool model fed by FULL, by INV          P  the plain model
  G13P, G14P  each weighed against P by the evidence in the problem, restarted wherever its tool changes rung or
              its tables take or lose charge
ORC is the exact oracle of the stream's mixture where that is defined.
Accuracy is over positions 3 to 23; log loss over all positions. "Last" is the last quarter of a stream.
An adopted term is "right" when it is the direction of at least one instance of a rule in the stream (reach14).
"After" cells of a rule cover its sequences that began after the tool adopted the first right term for it."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("ARC14_ARC12") or os.path.join(HERE, "..", "arc12"))
import analyse12 as A  # noqa: E402

TOOLS = ("FULL", "INV", "NULL")
SYS = ("G13", "G14", "P", "G13P", "G14P")


def cell(ok, loss, m):
    """[accuracy at positions 3..23, log loss, sequences] over the sequences of mask m."""
    return [float(ok[m][:, 3:].mean()), float(loss[m].mean()), int(m.sum())] if m.any() else None


def pos(ok, m):
    return [float(ok[m].mean()), int(m.sum())] if m.any() else None


def main(path, outp):
    Z = np.load(path); meta = json.loads(str(Z["meta"])); names = meta["names"]; C = meta["classes"]
    by_kind = {v["kind"]: n for n, v in C.items()}
    res = {"meta": {k: v for k, v in meta.items() if k != "streams"}, "streams": {}}
    for sn, sm in meta["streams"].items():
        g = lambda key: Z[f"{sn}/{key}"]
        xs = g("xs").astype(int); obs = g("obs"); kind = g("kind").astype(int); N = len(xs); idx = np.arange(N); uk = [int(q) for q in np.unique(kind)]
        kname = {q: names[str(q)] for q in uk}; kcls = {q: (C[kname[q]]["class"] if kname[q] in C else ("grammar" if q < 5 else ("affine" if q < 8 else ("planted" if q == 98 else "fresh")))) for q in uk}; kind_of = {kname[q]: q for q in uk}
        cls_of = np.array([kcls[int(q)] for q in kind]); when = {"all": np.ones(N, bool), "last": idx >= 3 * N // 4}
        masks = dict(when)
        for q in uk:
            for w in when:
                masks[f"kind/{kname[q]}/{w}"] = (kind == q) & when[w]
        for c in sorted(set(kcls.values())):
            for w in when:
                masks[f"class/{c}/{w}"] = (cls_of == c) & when[w]
        P = {n: g(f"p_{n}").astype(float) for n in TOOLS}
        if sm["has_oracle"]:
            P["ORC"] = g("orc").astype(float)
        ok = {n: p.argmax(-1) == xs for n, p in P.items()}
        loss = {n: A.nll(p if n == "ORC" else 0.95 * p + 0.05 / 7, xs) for n, p in P.items()}
        r = {"N": N, "kinds": [kname[q] for q in uk], "class_of": {kname[q]: kcls[q] for q in uk}, "tools": {n: {mn: cell(ok[n], loss[n], m) for mn, m in masks.items()} for n in P}, "seeds": {}}
        # what was adopted, and whether it is a direction of a rule in the stream
        want = {}
        for q in uk:
            for j in C.get(kname[q], {}).get("dirs", []):
                want.setdefault(int(j), []).append(kname[q])
        if sn in meta.get("planted", {}):
            want.setdefault(int(meta["planted"][sn][0]), []).append("planted")
        r["adopted"] = {}; first_right = {}
        for arm in ("INV", "NULL"):
            rows = []
            for jr in sm[arm]["journal"]:
                for txt, ev, n_expl, j in jr["adopted"]:
                    right = arm == "INV" and int(j) in want
                    rows.append({"at": jr["at"], "term": txt, "evidence": ev, "explains": n_expl, "right": bool(right), "rules": want.get(int(j), []) if arm == "INV" else []})
                    if right:
                        for nm in want[int(j)]:
                            first_right.setdefault(nm, jr["at"])
            r["adopted"][arm] = rows
        r["searches"] = {arm: [{k: v for k, v in jr.items() if k != "adopted"} for jr in sm[arm]["journal"]] for arm in ("INV", "NULL")}
        r["first_right_term_at"] = first_right
        r["after"] = {nm: {n: cell(ok[n], loss[n], (kind == kind_of[nm]) & (idx >= at)) for n in P} for nm, at in first_right.items()}
        rung = g("rung_INV").astype(int); tabI = g("tabled_INV"); tabF = g("tabled_FULL"); rungF = g("rung_FULL").astype(int); inv = (rung == 5) & ~tabI
        r["share"] = {"invented_in_charge": float(inv.mean()), "tabled": {"FULL": float(tabF.mean()), "INV": float(tabI.mean())},
                      "invented_by_class_last": {c: float(inv[(cls_of == c) & when["last"]].mean()) for c in sorted(set(kcls.values())) if ((cls_of == c) & when["last"]).any()}}
        r["where"] = {"invented": {n: pos(ok[n], inv) for n in P}, "tabled_INV": {n: pos(ok[n], tabI) for n in P}}
        r["steps"] = {arm: {"tool": float(g(f"steps_{arm}").sum()), "search": sm[arm]["search_steps"], "seconds": sm["seconds"][arm], "search_seconds": sm[arm]["search_seconds"]} for arm in TOOLS}
        r["state"] = {arm: {k: sm[arm][k] for k in ("laws_remembered", "templates", "tables_consulted", "tables_held")} for arm in TOOLS}
        r["terms"] = {arm: [t[2:] for t in sm[arm]["terms"]] for arm in TOOLS}
        r["identical_to_FULL"] = {arm: bool((g(f"p_{arm}") == g("p_FULL")).all()) for arm in ("INV", "NULL")}
        for k in range(3):
            Q = {"G13": g(f"p_G13_s{k}").astype(float), "G14": g(f"p_G14_s{k}").astype(float), "P": g(f"p_P_s{k}").astype(float)}
            Q["G13P"], _ = A.mixture([Q["G13"], Q["P"]], xs, obs, A.starts(rungF + 10 * tabF))
            Q["G14P"], w = A.mixture([Q["G14"], Q["P"]], xs, obs, A.starts(rung + 10 * tabI))
            oks = {n: p.argmax(-1) == xs for n, p in Q.items()}; ls = {n: A.nll(p, xs) for n, p in Q.items()}
            d = {n: {mn: cell(oks[n], ls[n], m) for mn, m in masks.items()} for n in Q}
            d["where"] = {"invented": {n: pos(oks[n], inv) for n in Q}}; d["weight_on_G14_where_invented"] = float(w[0][inv].mean()) if inv.any() else None
            d["after"] = {nm: {n: cell(oks[n], ls[n], (kind == kind_of[nm]) & (idx >= at)) for n in Q} for nm, at in first_right.items()}
            r["seeds"][str(k)] = d
        res["streams"][sn] = r; print(sn, flush=True)
    json.dump(res, open(outp, "w"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
