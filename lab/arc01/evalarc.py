"""ARC-01 evaluation: E1 (training-free sweep), E3 (reach), E4/E5 (architectural rivals, self-selection).
python3 -s evalarc.py <models dir> <out dir> e1|e3|e45"""
import sys, json, os, itertools, numpy as np, ad, model, tasks

MD, OD, WHAT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OD, exist_ok=True)

def load(name):
    z = np.load(os.path.join(MD, name + ".npz")); meta = json.loads(str(z["meta"]))
    P = model.init_params(56, meta["D"], meta["L"], 7, 0)
    ps = model.base_params(P); rec = None
    for i, p in enumerate(ps): p.v = z[f"p{i}"]
    if meta["rec"]:
        al = ad.const(z[f"p{len(ps)}"]); be = ad.const(z[f"p{len(ps) + 1}"])
        rec = {"s": meta["rec"][0], "d": meta["rec"][1], "alpha": al, "beta": be, "gate": None}
    return P, rec, meta

def dataset(name):
    spec = {"dev": (1000, 24, 0.35, 777), "devS": (500, 24, 0.12, 778), "ID": (2000, 24, 0.35, 901), "LONG": (1000, 48, 0.35, 902),
            "SPARSE": (2000, 24, 0.12, 903)}[name]
    n, Tn, p, seed = spec
    tok, xs, info = tasks.haw(n, Tn, p, np.random.default_rng(seed))
    return {"tok": tok, "xs": xs, "bayes": tasks.bayes(info), "gap": tasks.gap_since_obs(info)}

def probs(P, tok, rec, bs=500):
    out = []
    for i in range(0, len(tok), bs):
        z = model.forward(P, tok[i:i + bs], rec).v.astype(np.float64)
        z = z - z.max(-1, keepdims=True); e = np.exp(z); out.append(e / e.sum(-1, keepdims=True))
    return np.concatenate(out)

def metrics(p, ds):
    xs, pb = ds["xs"], ds["bayes"]
    nll = -np.log(np.take_along_axis(p, xs[..., None], -1)[..., 0] + 1e-12)
    nb = -np.log(np.take_along_axis(pb, xs[..., None], -1)[..., 0])
    best = pb >= pb.max(-1, keepdims=True) - 1e-9
    avoid = ~np.take_along_axis(best, p.argmax(-1)[..., None], -1)[..., 0]
    pt = np.take_along_axis(p, xs[..., None], -1)[..., 0]
    out = {"excess_nll": float((nll - nb).mean()), "nll": float(nll.mean()), "bayes_nll": float(nb.mean()),
           **{f"pass@{k}": float((1 - (1 - pt) ** k).mean()) for k in (1, 2, 4)},
           "acc": float((p.argmax(-1) == xs).mean()), "avoidable_err": float(avoid.mean())}
    g = ds["gap"]
    for lo, hi in [(1, 2), (3, 4), (5, 8), (9, 10 ** 9)]:
        sel = (g >= lo) & (g <= hi)
        out[f"excess_gap{lo}-{hi if hi < 10 ** 9 else 'inf'}"] = float((nll - nb)[sel].mean()) if sel.any() else None
    return out, avoid, nll - nb

def cfg(s, d, a, mix):
    return {"s": s, "d": d, "alpha": ad.const(np.float32(a)), "beta": ad.const(np.float32(1 - a if mix in ("convex", "normedc") else 1.0)),
            "gate": None, "norm": mix in ("normed", "normedc")}

GRID = [(s, d, a, mix) for s in range(1, 5) for d in range(0, s) for a in (0.05, 0.1, 0.2, 0.3, 0.5) for mix in ("convex", "additive")]
GRID_NORM = [(s, d, a, "normed") for s in range(1, 5) for d in range(0, s) for a in (0.03, 0.06, 0.09, 0.15, 0.25)]
GRID_NORMC = [(s, d, a, "normedc") for s in range(1, 5) for d in range(0, s) for a in (0.03, 0.06, 0.09, 0.15, 0.25)]

def auroc(score, label):
    score = np.asarray(score, float); label = np.asarray(label, bool)
    pos, neg = score[label], score[~label]
    if len(pos) == 0 or len(neg) == 0: return None
    order = np.argsort(np.concatenate([pos, neg]), kind="mergesort")
    ranks = np.empty(len(order)); allv = np.concatenate([pos, neg])[order]
    # average ranks for ties
    i = 0; r = np.arange(1, len(order) + 1, dtype=float)
    while i < len(allv):
        j = i
        while j + 1 < len(allv) and allv[j + 1] == allv[i]: j += 1
        r[i:j + 1] = (i + j + 2) / 2; i = j + 1
    ranks[order] = r
    return float((ranks[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))

def ent(p): return -(p * np.log(p + 1e-12)).sum(-1)

if WHAT == "e1":
    dev = dataset("dev"); tests = {k: dataset(k) for k in ("ID", "LONG", "SPARSE")}; res = {}
    for seed in (0, 1, 2):
        P, _, _ = load(f"P4_s{seed}")
        base_dev, _, _ = metrics(probs(P, dev["tok"], None), dev)
        rows = []
        for (s, d, a, mix) in GRID + GRID_NORM + GRID_NORMC:
            m, _, _ = metrics(probs(P, dev["tok"], cfg(s, d, a, mix)), dev)
            rows.append({"s": s, "d": d, "alpha": a, "mix": mix, **m})
        rows.sort(key=lambda r: r["excess_nll"])
        normedc = [r for r in rows if r["mix"] == "normedc"]
        normed = [r for r in rows if r["mix"] == "normed"]; rows = [r for r in rows if r["mix"] in ("convex", "additive")]
        best = rows[0]; bestn = normed[0]; bestc = normedc[0]
        if seed == 0:   # addendum B: is the best configuration task-dependent? sweep again on a sparse-observation dev split
            devS = dataset("devS"); base_S, _, _ = metrics(probs(P, devS["tok"], None), devS); rowsS = []
            for (s, d, a, mix) in GRID + GRID_NORM + GRID_NORMC:
                m, _, _ = metrics(probs(P, devS["tok"], cfg(s, d, a, mix)), devS)
                rowsS.append({"s": s, "d": d, "alpha": a, "mix": mix, "excess_nll": m["excess_nll"]})
            rowsS.sort(key=lambda r: r["excess_nll"]); bS = rowsS[0]; ball = min(rows + normed + normedc, key=lambda r: r["excess_nll"])
            dsS = tests["SPARSE"]
            task = {"devS_plain": base_S["excess_nll"], "devS_best": bS, "dev_best_any": {k: ball[k] for k in ("s", "d", "alpha", "mix")},
                    "same_config": all(bS[k] == ball[k] for k in ("s", "d", "alpha", "mix")),
                    "SPARSE_test_with_devS_best": metrics(probs(P, dsS["tok"], cfg(bS["s"], bS["d"], bS["alpha"], bS["mix"])), dsS)[0]["excess_nll"],
                    "SPARSE_test_with_dev_best": metrics(probs(P, dsS["tok"], cfg(ball["s"], ball["d"], ball["alpha"], ball["mix"])), dsS)[0]["excess_nll"]}
            print("task-dependence", json.dumps(task), flush=True)
        test = {}
        for k, ds in tests.items():
            mp, _, _ = metrics(probs(P, ds["tok"], None), ds)
            mb, _, _ = metrics(probs(P, ds["tok"], cfg(best["s"], best["d"], best["alpha"], best["mix"])), ds)
            mn, _, _ = metrics(probs(P, ds["tok"], cfg(bestn["s"], bestn["d"], bestn["alpha"], "normed")), ds)
            mp9, _, _ = metrics(probs(P, ds["tok"], cfg(bestn["s"], bestn["d"], 0.09, "normed")), ds)
            mc, _, _ = metrics(probs(P, ds["tok"], cfg(bestc["s"], bestc["d"], bestc["alpha"], "normedc")), ds)
            test[k] = {"plain": mp, "best_dev_config": mb, "best_dev_normed": mn, "normed_alpha_0.09_at_best_pair": mp9,
                       "rel_change_excess": (mb["excess_nll"] - mp["excess_nll"]) / mp["excess_nll"],
                       "rel_change_excess_normed": (mn["excess_nll"] - mp["excess_nll"]) / mp["excess_nll"],
                       "best_dev_normed_convex": mc, "rel_change_excess_normed_convex": (mc["excess_nll"] - mp["excess_nll"]) / mp["excess_nll"]}
        hi = [r for r in rows if r["alpha"] >= 0.3]
        res[f"P4_s{seed}"] = {"dev_plain": base_dev, "dev_grid": rows, "dev_grid_normed": normed, "dev_grid_normed_convex": normedc,
                              "best_normed_convex": {k: bestc[k] for k in ("s", "d", "alpha")}, **({"task_dependence": task} if seed == 0 else {}),
                              "best": {k: best[k] for k in ("s", "d", "alpha", "mix")}, "best_normed": {k: bestn[k] for k in ("s", "d", "alpha")},
                              "n_better_normed_dev": sum(r["excess_nll"] < base_dev["excess_nll"] for r in normed),
                              "n_better_than_plain_dev": sum(r["excess_nll"] < base_dev["excess_nll"] for r in rows),
                              "share_alpha_ge_0.3_worse": sum(r["excess_nll"] > base_dev["excess_nll"] for r in hi) / len(hi),
                              "test": test}
        print(json.dumps({"seed": seed, "best": res[f"P4_s{seed}"]["best"], "n_better": res[f"P4_s{seed}"]["n_better_than_plain_dev"],
                          "share_hi_worse": res[f"P4_s{seed}"]["share_alpha_ge_0.3_worse"],
                          "best_normed": res[f"P4_s{seed}"]["best_normed"], "n_better_normed": res[f"P4_s{seed}"]["n_better_normed_dev"],
                          "test_rel": {k: round(v["rel_change_excess"], 4) for k, v in test.items()},
                          "test_rel_normed": {k: round(v["rel_change_excess_normed"], 4) for k, v in test.items()},
                          "test_rel_normed_convex": {k: round(v["rel_change_excess_normed_convex"], 4) for k, v in test.items()}}), flush=True)
    json.dump(res, open(os.path.join(OD, "e1.json"), "w"), indent=1)

if WHAT == "e3":
    tests = {k: dataset(k) for k in ("ID", "LONG", "SPARSE")}; res = {}
    names = [n[:-4] for n in sorted(os.listdir(MD)) if n.endswith(".npz") and n.split("_")[0] in ("P4", "R4", "P8w")]
    for n in names:
        P, rec, meta = load(n); res[n] = {}
        for k, ds in tests.items():
            res[n][k], _, _ = metrics(probs(P, ds["tok"], rec), ds)
        print(n, {k: round(v["excess_nll"], 4) for k, v in res[n].items()}, flush=True)
    fam = {}
    for f in ("P4", "R4"):
        mem = [n for n in names if n.startswith(f + "_")]
        if len(mem) < 3: continue
        fam[f] = {}
        for k, ds in tests.items():
            pl = [probs(load(n)[0], ds["tok"], load(n)[1]) for n in mem]
            av = np.stack([metrics(p, ds)[1] for p in pl]); am = np.stack([p.argmax(-1) for p in pl])
            same = (am == am[0]).all(0)
            mix = np.mean(pl, 0)
            js = np.mean([(p * (np.log(p + 1e-12) - np.log(mix + 1e-12))).sum(-1) for p in pl], 0)
            fam[f][k] = {"unanimous_avoidable_rate": float((same & av[0]).mean()),
                         "any_avoidable_rate": float(av.any(0).mean()),
                         "unanimous_share_of_any": float((same & av[0]).sum() / max(1, av.any(0).sum())),
                         "auroc_disagreement_seed0": auroc(js.ravel(), av[0].ravel()),
                         "auroc_selfconf_seed0": auroc((1 - pl[0].max(-1)).ravel(), av[0].ravel())}
        print(f, {k: (round(v["unanimous_share_of_any"], 3), v["auroc_disagreement_seed0"]) for k, v in fam[f].items()}, flush=True)
    res["_self_consistency"] = fam
    json.dump(res, open(os.path.join(OD, "e3.json"), "w"), indent=1)

if WHAT == "e45":
    e1 = json.load(open(os.path.join(OD, "e1.json")))
    top = e1["P4_s0"]["dev_grid"][:5]
    rivals = [None] + [cfg(r["s"], r["d"], r["alpha"], r["mix"]) for r in top]
    names = ["plain"] + [f"s{r['s']}d{r['d']}a{r['alpha']}{r['mix'][0]}" for r in top]
    P0, _, _ = load("P4_s0"); seeds = [load(f"P4_s{i}")[0] for i in (0, 1, 2)]
    res = {"rivals": names}
    for split in ("dev", "ID", "LONG", "SPARSE"):
        ds = dataset(split)
        pr = [probs(P0, ds["tok"], c) for c in rivals]
        ps = [probs(S, ds["tok"], None) for S in seeds]
        def summary(plist):
            ms = [metrics(p, ds) for p in plist]; av = [m[1].ravel() for m in ms]
            phis = [float(np.corrcoef(av[i], av[j])[0, 1]) for i, j in itertools.combinations(range(len(av)), 2)]
            mix = np.mean(plist, 0)
            return {"members": [m[0]["excess_nll"] for m in ms], "mean_pair_phi": float(np.mean(phis)),
                    "oracle_avoidable_err": float(np.min(np.stack(av), 0).mean()),
                    "mixture": metrics(mix, ds)[0]}
        out = {"rivals6": summary(pr), "rivals3": summary(pr[:3]), "seeds3": summary(ps)}
        # disagreement among rivals vs self-confidence, for the plain configuration's avoidable error
        _, avoid0, _ = metrics(pr[0], ds)
        mix = np.mean(pr, 0)
        js = np.mean([(p * (np.log(p + 1e-12) - np.log(mix + 1e-12))).sum(-1) for p in pr], 0)
        selfc = 1 - pr[0].max(-1)
        out["auroc_disagreement"] = auroc(js.ravel(), avoid0.ravel())
        out["auroc_selfconf"] = auroc(selfc.ravel(), avoid0.ravel())
        mixs = np.mean(ps, 0)
        jss = np.mean([(p * (np.log(p + 1e-12) - np.log(mixs + 1e-12))).sum(-1) for p in ps], 0)
        out["auroc_seed_disagreement"] = auroc(jss.ravel(), metrics(ps[0], ds)[1].ravel())
        out["_feat"] = (js, selfc, avoid0)
        # E5: per-step choice by lowest entropy; loop on only when plain entropy > tau
        E = np.stack([ent(p) for p in pr]); pick = E.argmin(0)
        sel = np.take_along_axis(np.stack(pr), pick[None, ..., None], 0)[0]
        out["e5_min_entropy"] = metrics(sel, ds)[0]
        out["e5_plain"] = metrics(pr[0], ds)[0]; out["e5_best_fixed"] = metrics(pr[1], ds)[0]
        out["e5_mixture"] = metrics(mix, ds)[0]
        out["_ent0"] = ent(pr[0]); out["_pr"] = (pr[0], pr[1])
        res[split] = out; print(split, "done", flush=True)
    # tau for the entropy-triggered loop and the logistic combination, both fitted on dev only
    dv = res["dev"]; taus = np.quantile(dv["_ent0"], np.linspace(0, 1, 41))
    devds = dataset("dev")
    def trig(o, tau):
        p0, p1 = o["_pr"]; on = (o["_ent0"] > tau)[..., None]
        return np.where(on, p1, p0)
    scores = [(metrics(trig(dv, t), devds)[0]["excess_nll"], t) for t in taus]
    tau = min(scores)[1]; res["tau"] = float(tau)
    js, sc, y = dv["_feat"]; X = np.stack([np.ones(js.size), np.log(js.ravel() + 1e-9), np.log(sc.ravel() + 1e-9)], 1); yy = y.ravel().astype(float)
    w = np.zeros(3)
    for _ in range(300):
        pz = 1 / (1 + np.exp(-X @ w)); w += 0.5 * X.T @ (yy - pz) / len(yy)
    res["logit_w"] = w.tolist()
    for split in ("ID", "LONG", "SPARSE"):
        o = res[split]; ds = dataset(split)
        o["e5_entropy_trigger"] = metrics(trig(o, tau), ds)[0]
        js, sc, y = o["_feat"]; X = np.stack([np.ones(js.size), np.log(js.ravel() + 1e-9), np.log(sc.ravel() + 1e-9)], 1)
        o["auroc_combined"] = auroc(X @ w, y.ravel())
    for split in res:
        if isinstance(res[split], dict):
            for k in [k for k in res[split] if k.startswith("_")]: del res[split][k]
    json.dump(res, open(os.path.join(OD, "e45.json"), "w"), indent=1)
    for split in ("ID", "LONG", "SPARSE"):
        o = res[split]
        print(split, json.dumps({"phi_rivals3": round(o["rivals3"]["mean_pair_phi"], 3), "phi_seeds3": round(o["seeds3"]["mean_pair_phi"], 3),
                                 "mix_rivals3": round(o["rivals3"]["mixture"]["excess_nll"], 4), "mix_seeds3": round(o["seeds3"]["mixture"]["excess_nll"], 4),
                                 "auc_dis": o["auroc_disagreement"], "auc_self": o["auroc_selfconf"], "auc_comb": o["auroc_combined"],
                                 "plain": round(o["e5_plain"]["excess_nll"], 4), "minent": round(o["e5_min_entropy"]["excess_nll"], 4),
                                 "trigger": round(o["e5_entropy_trigger"]["excess_nll"], 4), "mix6": round(o["e5_mixture"]["excess_nll"], 4)}))
