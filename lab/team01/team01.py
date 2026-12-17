#!/usr/bin/env python3
"""TEAM-01 analysis: can the next team member's new finds be predicted before it is called?

Input: the compact per-item file written by fetch_helm.py (public benchmark
results; no model is called here).  Output: one JSON of aggregates.  Members
are labelled by accuracy rank and organisations by an index, so no name from
the source data is written out.

Team value is coverage with a verifier: an item counts as found when at least
one member of the team gets it right.  The question is which member to add.

Rules compared (all use calibration items only):
  ACC  most accurate remaining member                     (rank / reputation)
  DOM  accuracy per scenario, weighted by where the team misses   (task type)
  RES  most calibration items hit that the team missed    (item-level novelty)
  FAM  most accurate remaining member from another organisation
  ROUTE  a different member for each scenario: the most accurate there
and three reference lines on the test items: RANDOM (mean over candidates),
ORACLE (best single candidate in hindsight) and ORACLE_S (best candidate for
each scenario in hindsight).

Further analyses: how far a candidate's new finds can be predicted from
calibration items at all (predictability), and what a further member's
dissent from two agreeing incumbents is worth as a warning (alarm).

Usage: team01.py <datadir> <out.json> [--quick]
"""
import collections, json, math, os, sys
import numpy as np

OPEN = ("gsm", "math", "omni_math")          # free-form answers, chance near 0
CHOICES = {"gpqa": 4}                        # options, where answers cannot be read to count them
SEED = 20261217


# ---------------------------------------------------------------- loading
def load(datadir):
    per = collections.defaultdict(dict)       # scenario -> model -> {id: row}
    for line in open(os.path.join(datadir, "items.jsonl")):
        d = json.loads(line)
        per[d["scenario"]][d["model"]] = {r[0]: r[1:] for r in d["rows"]}
    scen_models = {s: set(v) for s, v in per.items()}
    keep_ids, complete = {}, {}
    for s, mm in per.items():
        cnt = collections.Counter(i for rows in mm.values() for i in rows)
        ids = sorted(i for i, c in cnt.items() if c >= 0.95 * len(mm))
        keep_ids[s] = ids
        complete[s] = {m for m, rows in mm.items() if all(i in rows for i in ids)}
    models = sorted(set.intersection(*complete.values()))
    scen = sorted(per)
    X, ANS, sidx, RT = [], [], [], []
    for k, s in enumerate(scen):
        ids = keep_ids[s]
        X.append(np.array([[per[s][m][i][0] for i in ids] for m in models], dtype=np.uint8))
        ANS.append(np.array([[per[s][m][i][1] for i in ids] for m in models], dtype=object))
        RT.append(np.array([[per[s][m][i][2] for i in ids] for m in models], dtype=float))
        sidx += [k] * len(ids)
    X = np.concatenate(X, 1); ANS = np.concatenate(ANS, 1); RT = np.concatenate(RT, 1)
    sidx = np.array(sidx)
    acc = X.mean(1)
    order = np.argsort(-acc, kind="stable")
    X, ANS, RT = X[order], ANS[order], RT[order]
    for j in range(ANS.shape[0]):               # an answer that could not be read never agrees with another
        ANS[j, ANS[j] == "?"] = "?%d" % j
    models = [models[i] for i in order]
    orgs_raw = [m.split("_")[0].lower() for m in models]
    org_ids = {o: k for k, o in enumerate(sorted(set(orgs_raw)))}
    org = np.array([org_ids[o] for o in orgs_raw])
    dom_names = sorted({s.split(":")[0] for s in scen})
    dom = np.array([dom_names.index(scen[k].split(":")[0]) for k in sidx])
    is_open = np.array([scen[k].split(":")[0] in OPEN for k in sidx])
    info = {"n_models_all": len(set.union(*scen_models.values())), "n_models": len(models),
            "n_items": int(X.shape[1]), "n_scenarios": len(scen), "n_orgs": len(org_ids),
            "scenarios": [{"key": s, "items": len(keep_ids[s]), "runs": len(per[s]),
                           "open": s.split(":")[0] in OPEN} for s in scen]}
    return {"X": X, "ANS": ANS, "RT": RT, "sidx": sidx, "dom": dom, "org": org,
            "is_open": is_open, "scen": scen, "names": models, "info": info, "dom_names": dom_names}


# ---------------------------------------------------------------- selection ladder
def split(rng, sidx, frac=0.5, n_cal=None):
    """Calibration mask, stratified by scenario."""
    n = len(sidx); cal = np.zeros(n, bool)
    for k in np.unique(sidx):
        idx = np.flatnonzero(sidx == k)
        c = int(round(len(idx) * (frac if n_cal is None else n_cal / n)))
        c = min(max(c, 1), len(idx) - 1)
        cal[rng.choice(idx, c, replace=False)] = True
    return cal


def teams_from(acc_cal, org):
    """Incumbent teams, chosen on calibration accuracy only: the ten best
    members singly, the ten pairs among the best five, and the best member
    paired with the best member from another organisation."""
    top = np.argsort(-acc_cal, kind="stable")
    t = [[int(a)] for a in top[:10]]
    t += [[int(top[i]), int(top[j])] for i in range(5) for j in range(i + 1, 5)]
    other = next(int(j) for j in top[1:] if org[j] != org[top[0]])
    t.append([int(top[0]), other])
    return t


RULES = ("ACC", "DOM", "RES", "FAM", "ROUTE", "RANDOM", "ORACLE", "ORACLE_S")


def ladder(X, sidx, org, cal, w=None):
    """Held-out new finds per test item for each rule and each incumbent team.
    Returns gains [team, rule], picks [team, rule] (member index, -1 if n/a) and
    the accuracy rank of each pick among the candidates."""
    m, n = X.shape
    w = np.ones(n) if w is None else w
    test = ~cal
    Xw = X * w
    nsc = int(sidx.max()) + 1
    ind = np.zeros((n, nsc)); ind[np.arange(n), sidx] = 1
    calw = (w * cal)[:, None] * ind                       # n x scen
    acc_s = (X @ calw) / np.maximum(calw.sum(0), 1e-12)   # m x scen, calibration accuracy by scenario
    acc_cal = Xw[:, cal].sum(1) / w[cal].sum()
    wt = w[test].sum()
    teams = teams_from(acc_cal, org)
    G = np.zeros((len(teams), len(RULES))); P = -np.ones((len(teams), len(RULES)), int)
    RK = -np.ones((len(teams), len(RULES)), int)
    for t, S in enumerate(teams):
        miss = ~X[S].any(0)
        mc, mt = miss & cal, miss & test
        cand = np.ones(m, bool); cand[S] = False
        res = Xw[:, mc].sum(1)
        missmass = (w * mc) @ ind
        dom = acc_s @ missmass
        gain = Xw[:, mt].sum(1) / wt
        eps = acc_cal * 1e-6                               # ties go to the more accurate
        neg = np.where(cand, 0.0, -np.inf)
        picks = {"ACC": int(np.argmax(acc_cal + neg)),
                 "DOM": int(np.argmax(dom + eps + neg)),
                 "RES": int(np.argmax(res + eps + neg)),
                 "FAM": int(np.argmax(acc_cal + np.where(cand & ~np.isin(org, org[S]), 0.0, -np.inf)))}
        rank = np.empty(m, int); rank[np.argsort(-(acc_cal + neg), kind="stable")] = np.arange(m)
        gain_s = (X @ ((w * mt)[:, None] * ind)) / wt       # m x scen, test finds by scenario
        route = np.argmax(acc_s + eps[:, None] + neg[:, None], 0)
        for r, name in enumerate(RULES):
            if name == "RANDOM":
                G[t, r] = gain[cand].mean()
            elif name == "ROUTE":
                G[t, r] = gain_s[route, np.arange(nsc)].sum()
            elif name == "ORACLE_S":
                G[t, r] = (gain_s + neg[:, None]).max(0).sum()
            elif name == "ORACLE":
                j = int(np.argmax(gain + neg)); G[t, r] = gain[j]; P[t, r] = j; RK[t, r] = rank[j]
            else:
                j = picks[name]; G[t, r] = gain[j]; P[t, r] = j; RK[t, r] = rank[j]
    return G, P, RK


def run_ladder(X, sidx, org, reps, seed, frac=0.5, n_cal=None, boot=False):
    """Mean gains over random splits.  With boot=True every replicate also
    resamples items (multinomial weights within scenario), for intervals."""
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(reps):
        w = None
        if boot:
            w = np.zeros(X.shape[1])
            for k in np.unique(sidx):
                idx = np.flatnonzero(sidx == k)
                w[idx] = rng.multinomial(len(idx), np.ones(len(idx)) / len(idx))
        cal = split(rng, sidx, frac, n_cal)
        out.append(ladder(X, sidx, org, cal, w))
    G = np.array([o[0] for o in out]); P = np.array([o[1] for o in out]); RK = np.array([o[2] for o in out])
    return G, P, RK


def contrasts(G):
    """Paired differences in held-out finds per 1,000 test items, team-averaged."""
    r = {n: k for k, n in enumerate(RULES)}
    g = G.mean(1) * 1000.0                                 # reps x rules
    return {"RES-ACC": g[:, r["RES"]] - g[:, r["ACC"]], "DOM-ACC": g[:, r["DOM"]] - g[:, r["ACC"]],
            "RES-DOM": g[:, r["RES"]] - g[:, r["DOM"]], "FAM-ACC": g[:, r["FAM"]] - g[:, r["ACC"]],
            "ROUTE-ACC": g[:, r["ROUTE"]] - g[:, r["ACC"]],
            **{n: g[:, r[n]] for n in RULES}}


def summarise(c_point, c_boot=None):
    s = {}
    for k, v in c_point.items():
        s[k] = {"mean": round(float(v.mean()), 3), "share_of_splits_above_0": round(float((v > 0).mean()), 3)}
        if c_boot is not None:
            lo, hi = np.percentile(c_boot[k], [2.5, 97.5])
            s[k]["boot95"] = [round(float(lo), 3), round(float(hi), 3)]
    return s


# ---------------------------------------------------------------- one-ability worlds
def guess_rate(ANS, X, cols, is_open_s, name=""):
    """Chance of a correct blind guess in a scenario: one over the number of
    answer strings that each take at least 2% of the ten best members' answers
    (or over the declared number of options where answers cannot be read)."""
    if is_open_s:
        return 0.0
    allv = ANS[:10][:, cols].ravel().tolist()
    c = collections.Counter(v for v in allv if not str(v).startswith("?"))
    tot = sum(c.values())
    if tot < 0.5 * len(allv):
        return 1.0 / CHOICES.get(name, 4)
    k = sum(1 for v in c.values() if v >= 0.02 * tot)
    return 1.0 / max(k, 2)


def fit_rasch(X, g, iters=300, prior_sd=3.0):
    """P(correct) = g_i + (1 - g_i) * sigmoid(a_j - b_i); ridge prior; damped
    diagonal Newton steps, members and items in turn."""
    m, n = X.shape
    a = np.zeros(m); b = np.zeros(n); lam = 1.0 / prior_sd ** 2
    for _ in range(iters):
        for axis in (1, 0):
            s = 1 / (1 + np.exp(-(a[:, None] - b[None, :])))
            p = np.clip(g[None, :] + (1 - g[None, :]) * s, 1e-9, 1 - 1e-9)
            dp = (1 - g[None, :]) * s * (1 - s)
            grad = (X - p) / (p * (1 - p)) * dp
            info = dp * dp / (p * (1 - p))
            if axis == 1:
                a += 0.7 * (grad.sum(1) - lam * a) / (info.sum(1) + lam)
            else:
                b -= 0.7 * (grad.sum(0) + lam * b) / (info.sum(0) + lam)
    s = 1 / (1 + np.exp(-(a[:, None] - b[None, :])))
    return g[None, :] + (1 - g[None, :]) * s


def null_probs(D, per_domain):
    """Fitted success probabilities under one ability per member (per_domain
    False) or one ability per member and domain (True)."""
    X, sidx, dom = D["X"], D["sidx"], D["dom"]
    g = np.zeros(X.shape[1])
    for k in np.unique(sidx):
        cols = np.flatnonzero(sidx == k)
        g[cols] = guess_rate(D["ANS"], X, cols, bool(D["is_open"][cols[0]]), D["scen"][k].split(":")[0])
    if not per_domain:
        return fit_rasch(X, g)
    Pm = np.zeros(X.shape)
    for d in np.unique(dom):
        cols = np.flatnonzero(dom == d)
        Pm[:, cols] = fit_rasch(X[:, cols], g[cols])
    return Pm


def null_contrasts(Pm, sidx, org, worlds, reps, seed, frac=0.5, n_cal=None, cols=None):
    rng = np.random.default_rng(seed)
    acc = collections.defaultdict(list)
    for wd in range(worlds):
        Xs = (rng.random(Pm.shape) < Pm).astype(np.uint8)
        if cols is not None:
            Xs = Xs[:, cols]
        G, _, _ = run_ladder(Xs, sidx if cols is None else sidx[cols], org, reps, seed + 1000 + wd, frac, n_cal)
        for k, v in contrasts(G).items():
            acc[k].append(float(v.mean()))
    return {k: {"mean": round(float(np.mean(v)), 3), "sd": round(float(np.std(v, ddof=1)), 3),
                "min": round(float(np.min(v)), 3), "max": round(float(np.max(v)), 3)} for k, v in acc.items()}


# ---------------------------------------------------------------- other analyses
def family_effect(X, org, boots, seed):
    """Residual hit rate of a same-organisation candidate minus that of
    other-organisation candidates within 0.03 accuracy, for each of the ten
    best members as the incumbent.  Interval by resampling items."""
    rng = np.random.default_rng(seed)
    m, n = X.shape

    def stat(w):
        acc = (X * w).sum(1) / w.sum(); d = []
        for a in range(10):
            miss = (X[a] == 0) * w
            if miss.sum() == 0:
                continue
            r = (X * miss).sum(1) / miss.sum()
            other = org != org[a]
            for j in np.flatnonzero(~other):
                if j == a:
                    continue
                comp = other & (np.abs(acc - acc[j]) <= 0.03)
                if comp.any():
                    d.append(r[j] - r[comp].mean())
        return (float(np.mean(d)), len(d)) if d else (float("nan"), 0)

    point, npairs = stat(np.ones(n))
    bs = [stat(rng.multinomial(n, np.ones(n) / n).astype(float))[0] for _ in range(boots)]
    lo, hi = np.nanpercentile(bs, [2.5, 97.5]) if bs else (float("nan"), float("nan"))
    return {"same_minus_other_residual_hit_rate": round(point, 4), "pairs": npairs,
            "boot95": [round(float(lo), 4), round(float(hi), 4)]}


def weak_reach(X, Pm, worlds, seed):
    """Share of the two best members' joint misses that at least one member from
    the less accurate half gets right: observed, and in simulated worlds."""
    rng = np.random.default_rng(seed)

    def reach(Z):
        acc = Z.mean(1); o = np.argsort(-acc, kind="stable")
        miss = ~Z[o[:2]].any(0)
        if miss.sum() == 0:
            return float("nan"), 0
        weak = o[len(o) // 2:]
        return float(Z[weak][:, miss].any(0).mean()), int(miss.sum())

    obs, nmiss = reach(X)
    sims = [reach((rng.random(Pm.shape) < Pm).astype(np.uint8))[0] for _ in range(worlds)]
    return {"observed": round(obs, 4), "team_misses": nmiss, "null_mean": round(float(np.nanmean(sims)), 4),
            "null_sd": round(float(np.nanstd(sims, ddof=1)), 4)}


def upsets(G, P, RK, m):
    """How often RES picks a member from the less accurate half of the
    candidates, and how often such a pick beats ACC's pick on the test items."""
    r = {n: k for k, n in enumerate(RULES)}
    half = (m - 1) // 2
    weak = RK[:, :, r["RES"]] >= half
    wins = G[:, :, r["RES"]] > G[:, :, r["ACC"]]
    differs = P[:, :, r["RES"]] != P[:, :, r["ACC"]]
    return {"res_pick_differs_from_acc": round(float(differs.mean()), 4),
            "res_pick_in_weaker_half": round(float(weak.mean()), 4),
            "weak_pick_and_beats_acc": round(float((weak & wins).mean()), 4),
            "median_rank_of_res_pick": float(np.median(RK[:, :, r["RES"]])),
            "median_rank_of_oracle_pick": float(np.median(RK[:, :, r["ORACLE"]])),
            "oracle_pick_in_weaker_half": round(float((RK[:, :, r["ORACLE"]] >= half).mean()), 4)}


def agreement_signal(X, ANS, cols):
    """Multiple choice only.  Incumbents a, b from the five best members (a the
    more accurate); third member j from the rest of the ten best.  How often is
    j right when the incumbents share a wrong answer, and when they disagree
    and a is wrong?"""
    Xc, Ac = X[:, cols], ANS[:, cols]
    acc = Xc.mean(1); o = np.argsort(-acc, kind="stable")[:10]
    t = collections.Counter()
    for ia in range(5):
        for ib in range(ia + 1, 5):
            a, b = o[ia], o[ib]
            agree = Ac[a] == Ac[b]
            aw = Xc[a] == 0
            t["items"] += len(cols); t["agree"] += int(agree.sum()); t["agree_wrong"] += int((agree & aw).sum())
            t["disagree"] += int((~agree).sum()); t["disagree_a_wrong"] += int((~agree & aw).sum())
            t["disagree_both_wrong"] += int((~agree & aw & (Xc[b] == 0)).sum())
            for j in o:
                if j in (a, b):
                    continue
                t["j_n_agree_wrong"] += int((agree & aw).sum()); t["j_hit_agree_wrong"] += int((Xc[j] == 1)[agree & aw].sum())
                dw = ~agree & aw
                t["j_n_dis_a_wrong"] += int(dw.sum()); t["j_hit_dis_a_wrong"] += int((Xc[j] == 1)[dw].sum())
                bw = dw & (Xc[b] == 0)
                t["j_n_dis_both_wrong"] += int(bw.sum()); t["j_hit_dis_both_wrong"] += int((Xc[j] == 1)[bw].sum())
                sw = agree & aw & (Xc[j] == 0)
                t["j_wrong_given_agree_wrong"] += int(sw.sum()); t["j_same_wrong_answer"] += int((Ac[j] == Ac[a])[sw].sum())
    q = lambda x, y: round(t[x] / t[y], 4) if t[y] else None
    return {"pairs": 10, "share_incumbents_agree": q("agree", "items"),
            "share_wrong_given_agree": q("agree_wrong", "agree"),
            "share_a_wrong_given_disagree": q("disagree_a_wrong", "disagree"),
            "third_right_given_shared_wrong_answer": q("j_hit_agree_wrong", "j_n_agree_wrong"),
            "third_right_given_disagree_and_a_wrong": q("j_hit_dis_a_wrong", "j_n_dis_a_wrong"),
            "third_right_given_disagree_and_both_wrong": q("j_hit_dis_both_wrong", "j_n_dis_both_wrong"),
            "third_repeats_the_shared_wrong_answer": q("j_same_wrong_answer", "j_wrong_given_agree_wrong"),
            "n_shared_wrong": t["agree_wrong"], "n_disagree_a_wrong": t["disagree_a_wrong"]}


def time_to_find(X, RT, sidx, reps, seed, k=3):
    """Calls are made one at a time until a verified find or k calls.  Orders:
    by accuracy; by accuracy per second; greedy by calibration items still
    unfound per second.  Reports coverage after k calls and mean seconds spent
    per test item (runtimes are the benchmark's own measured means)."""
    rng = np.random.default_rng(seed)
    sec = np.where(RT >= 0, RT, np.nan); sec = np.nanmean(sec, 1)
    ok = np.isfinite(sec) & (sec > 0)
    if ok.sum() < 5:
        return {"skipped": "no runtimes"}
    Xo, so = X[ok], sec[ok]
    res = collections.defaultdict(list)
    for _ in range(reps):
        cal = split(rng, sidx); test = ~cal
        acc = Xo[:, cal].mean(1)
        orders = {"by_accuracy": list(np.argsort(-acc, kind="stable")[:k]),
                  "by_accuracy_per_second": list(np.argsort(-acc / so, kind="stable")[:k])}
        left = cal.copy(); g = []
        for _ in range(k):
            sc = Xo[:, left].sum(1) / so
            if g:
                sc[g] = -1
            j = int(np.argmax(sc)); g.append(j); left &= Xo[j] == 0
        orders["greedy_new_finds_per_second"] = g
        left = cal.copy(); g2 = []
        for _ in range(k):
            sc = Xo[:, left].sum(1).astype(float)
            if g2:
                sc[g2] = -1
            j = int(np.argmax(sc)); g2.append(j); left &= Xo[j] == 0
        orders["greedy_new_finds"] = g2
        for name, od in orders.items():
            alive = test.copy(); spent = 0.0
            for j in od:
                spent += alive.sum() * so[j]; alive &= Xo[j] == 0
            res[name + ".coverage"].append(1 - alive.sum() / test.sum())
            res[name + ".seconds_per_item"].append(spent / test.sum())
    return {k2: round(float(np.mean(v)), 4) for k2, v in sorted(res.items())}


def _rank(x):
    u, inv, cnt = np.unique(x, return_inverse=True, return_counts=True)
    return (np.cumsum(cnt) - (cnt + 1) / 2.0)[inv]          # average ranks for ties


def _corr(x, y):
    """Rank correlation; nan when either side is constant."""
    if len(x) < 5:
        return float("nan")
    x, y = _rank(np.asarray(x, float)), _rank(np.asarray(y, float))
    x = x - x.mean(); y = y - y.mean()
    d = math.sqrt(float((x * x).sum() * (y * y).sum()))
    return float((x * y).sum() / d) if d > 0 else float("nan")


def _resid(h, a):
    """h minus a cubic in logit accuracy fitted across the candidates.  (A plain
    mean over the nearest members in accuracy leaves a false signal of about
    0.2 in a one-ability world, from its bias at the ends; sim_worlds.py
    checks that this fit leaves none.)"""
    c = np.clip(a, 1e-3, 1 - 1e-3)
    z = np.log(c / (1 - c)); z = (z - z.mean()) / (z.std() + 1e-9)
    A = np.vstack([z ** d for d in range(4)]).T
    coef, *_ = np.linalg.lstsq(A, h, rcond=None)
    return h - A @ coef


PRED_KEYS = ("accuracy_predicts_new_finds", "calibration_new_finds_predict_new_finds",
             "stable_beyond_accuracy", "stable_beyond_accuracy_and_family", "team_misses_per_half")


def predictability(X, sidx, org, reps, seed, boot=False):
    """How far can a candidate's new finds be predicted before it is called?
    Items are split in two halves.  For an incumbent team, each candidate has
    a hit rate on the team's misses in each half (h1, h2) and an accuracy on
    the items the team got right in each half (a1, a2; other items than the
    misses, so the two carry separate sampling noise).  Across candidates:
      accuracy_predicts_new_finds              corr(a1, h2)
      calibration_new_finds_predict_new_finds  corr(h1, h2)
      stable_beyond_accuracy                   corr(e1, e2), e = h minus its fitted
                                               value given accuracy (see _resid)
      stable_beyond_accuracy_and_family        the same after removing the mean of e
                                               within same-organisation and
                                               other-organisation candidates
    Rank correlations, averaged over the incumbent teams of the ladder."""
    rng = np.random.default_rng(seed)
    m, n = X.shape
    out = {k: [] for k in PRED_KEYS}
    for _ in range(reps):
        w = np.ones(n)
        if boot:
            for k in np.unique(sidx):
                idx = np.flatnonzero(sidx == k)
                w[idx] = rng.multinomial(len(idx), np.ones(len(idx)) / len(idx))
        cal = split(rng, sidx)
        acc_cal = (X * w)[:, cal].sum(1) / w[cal].sum()
        rows = []
        for S in teams_from(acc_cal, org):
            miss = ~X[S].any(0)
            m1, m2 = (miss & cal) * w, (miss & ~cal) * w
            r1, r2 = (~miss & cal) * w, (~miss & ~cal) * w
            if min(m1.sum(), m2.sum()) < 5:
                continue
            cand = np.ones(m, bool); cand[S] = False
            h1, h2 = (X @ m1)[cand] / m1.sum(), (X @ m2)[cand] / m2.sum()
            a1, a2 = (X @ r1)[cand] / r1.sum(), (X @ r2)[cand] / r2.sum()
            e1, e2 = _resid(h1, a1), _resid(h2, a2)
            same = np.isin(org, org[S])[cand]
            f1, f2 = e1.copy(), e2.copy()
            for g in (same, ~same):
                if g.sum() > 1:
                    f1[g] -= e1[g].mean(); f2[g] -= e2[g].mean()
            rows.append([_corr(a1, h2), _corr(h1, h2), _corr(e1, e2), _corr(f1, f2), (m1.sum() + m2.sum()) / 2])
        if rows:
            for k, v in zip(PRED_KEYS, np.nanmean(np.array(rows), 0)):
                out[k].append(float(v))
    return {k: np.array(v) for k, v in out.items()}


def predictability_block(X, sidx, org, R, B, W, seed, nulls, cols):
    Xv, sv = X[:, cols], sidx[cols]
    obs = predictability(Xv, sv, org, R, seed)
    bt = predictability(Xv, sv, org, B, seed + 1, boot=True)
    if not len(obs[PRED_KEYS[0]]):
        return {"skipped": "fewer than five team misses in a half"}
    res = {}
    for k in PRED_KEYS:
        res[k] = {"mean": round(float(np.nanmean(obs[k])), 4)}
        if len(bt[k]):
            lo, hi = np.nanpercentile(bt[k], [2.5, 97.5])
            res[k]["boot95"] = [round(float(lo), 4), round(float(hi), 4)]
    for label, Pm in nulls.items():
        rng = np.random.default_rng(seed + 2)
        sims = collections.defaultdict(list)
        for wd in range(W):
            Xs = (rng.random(Pm.shape) < Pm).astype(np.uint8)[:, cols]
            p = predictability(Xs, sv, org, max(R // 10, 5), seed + 3 + wd)
            for k in PRED_KEYS:
                if len(p[k]):
                    sims[k].append(float(np.nanmean(p[k])))
        res[label] = {k: {"mean": round(float(np.mean(v)), 4), "sd": round(float(np.std(v, ddof=1)), 4)}
                      for k, v in sims.items() if len(v) > 1}
    return res


def alarm(X, ANS, org, cols):
    """A further member as a warning light, no verifier.  Incumbents are the
    ten pairs among the five most accurate members; only items where the two
    give the same readable answer count.  A third member 'flags' the item when
    its readable answer differs from theirs.  Per group of third members:
    how often it flags when the pair is wrong and when the pair is right, the
    share of its flags that are true, and flags checked per true flag."""
    Xc, Ac = X[:, cols], ANS[:, cols]
    m = Xc.shape[0]
    o = np.argsort(-Xc.mean(1), kind="stable")
    rank = np.empty(m, int); rank[o] = np.arange(m)
    unread = np.array([[str(v).startswith("?") for v in row] for row in Ac])
    tier = [("ten_best", "upper_half", "lower_half")[0 if r < 10 else (1 if r < m // 2 else 2)] for r in rank]
    t = collections.Counter()
    for ia in range(5):
        for ib in range(ia + 1, 5):
            a, b = int(o[ia]), int(o[ib])
            agree = (Ac[a] == Ac[b]) & ~unread[a]
            wrong, right = agree & (Xc[a] == 0), agree & (Xc[a] == 1)
            for j in range(m):
                if j in (a, b):
                    continue
                ok = ~unread[j]
                dis = (Ac[j] != Ac[a]) & ok
                fam = "same_family" if org[j] in (org[a], org[b]) else "other_family"
                c = (int((wrong & ok).sum()), int((dis & wrong).sum()), int((right & ok).sum()),
                     int((dis & right).sum()), int((wrong & ok & (Xc[j] == 1)).sum()))
                for g in ("everyone", fam, tier[j], tier[j] + "." + fam):
                    for name, v in zip(("n_wrong", "flag_wrong", "n_right", "flag_right", "third_right"), c):
                        t[g, name] += v
    out = {}
    for g in sorted({k[0] for k in t}):
        nw, nr, fw, fr = t[g, "n_wrong"], t[g, "n_right"], t[g, "flag_wrong"], t[g, "flag_right"]
        if nw < 50 or nr < 50 or fw == 0:
            continue
        out[g] = {"flags_when_pair_wrong": round(fw / nw, 4), "flags_when_pair_right": round(fr / nr, 4),
                  "likelihood_ratio_of_a_flag": round((fw / nw) / (fr / nr), 3) if fr else None,
                  "share_of_flags_that_are_true": round(fw / (fw + fr), 4),
                  "flags_checked_per_true_flag": round((fw + fr) / fw, 2),
                  "third_right_when_pair_wrong": round(t[g, "third_right"] / nw, 4),
                  "pair_wrong_share": round(nw / (nw + nr), 4), "pair_wrong_cases": nw}
    return out


def rescue(X, cols):
    """Correctness only, no answer strings.  On items that two of the five most
    accurate members both get wrong (ten pairs), how often is a third member
    right, by its accuracy tier?  Where a miss reflects difficulty, stronger
    members rescue more; where it reflects a wrong key or a blind guess, a
    weak member does about as well as a strong one."""
    Xc = X[:, cols]
    m = Xc.shape[0]
    o = np.argsort(-Xc.mean(1), kind="stable")
    rank = np.empty(m, int); rank[o] = np.arange(m)
    tier = np.where(rank < 10, 0, np.where(rank < m // 2, 1, 2))
    hit = np.zeros(3); tot = np.zeros(3); nb = 0
    for ia in range(5):
        for ib in range(ia + 1, 5):
            a, b = int(o[ia]), int(o[ib])
            both = (Xc[a] == 0) & (Xc[b] == 0)
            nb += int(both.sum())
            r = Xc[:, both].sum(1).astype(float)
            for j in range(m):
                if j not in (a, b):
                    hit[tier[j]] += r[j]; tot[tier[j]] += both.sum()
    if nb == 0:
        return {"skipped": "no joint misses"}
    q = [round(float(hit[k] / tot[k]), 4) if tot[k] else None for k in range(3)]
    return {"both_wrong_cases": nb, "third_right.ten_best": q[0], "third_right.upper_half": q[1],
            "third_right.lower_half": q[2],
            "lower_half_over_ten_best": round(q[2] / q[0], 3) if q[0] and q[2] is not None else None}


def answer_checks(X, ANS, cols):
    """Instrument check for the short answers: how many of the ten best
    members' answers could be read, and whether two members who are both
    marked right gave the same short answer."""
    Xc, Ac = X[:10][:, cols], ANS[:10][:, cols]
    read = np.array([[not str(v).startswith("?") for v in row] for row in Ac])
    same = tot = 0
    for a in range(10):
        for b in range(a + 1, 10):
            both = (Xc[a] == 1) & (Xc[b] == 1)
            tot += int(both.sum()); same += int((Ac[a] == Ac[b])[both].sum())
    return {"answers_read_share": round(float(read.mean()), 4),
            "two_right_members_same_answer": round(same / tot, 4) if tot else None}


def suspect_items(X, ANS):
    """Items whose truth label is in doubt: at least eight of the ten most
    accurate members give one identical answer and it is marked wrong."""
    o = np.argsort(-X.mean(1), kind="stable")[:10]
    bad = np.zeros(X.shape[1], bool)
    for i in range(X.shape[1]):
        wrong = [ANS[j, i] for j in o if X[j, i] == 0]
        if len(wrong) >= 8 and collections.Counter(wrong).most_common(1)[0][1] >= 8:
            bad[i] = True
    return bad


VOTE_RULES = ("ACC", "ENS", "FAM", "RANDOM", "ORACLE")


def vote_ladder(X, ANS, sidx, org, reps, seed, boot=False):
    """No verifier: the team's answer is the plurality of three members, and the
    more accurate incumbent decides a three-way split.  Incumbents are the ten
    pairs among the five most accurate members on calibration items.  The third
    voter is chosen by ACC (most accurate remaining), ENS (best calibration
    accuracy of the three-member vote) or FAM.  Values are accuracy points
    gained over the better incumbent alone, per 1,000 test items."""
    rng = np.random.default_rng(seed)
    m, n = X.shape
    Xi = X.astype(np.int8)
    out = []
    for _ in range(reps):
        w = np.ones(n)
        if boot:
            for k in np.unique(sidx):
                idx = np.flatnonzero(sidx == k)
                w[idx] = rng.multinomial(len(idx), np.ones(len(idx)) / len(idx))
        cal = split(rng, sidx); test = ~cal
        acc_cal = (X * w)[:, cal].sum(1) / w[cal].sum()
        top = np.argsort(-acc_cal, kind="stable")[:5]
        row = []
        for ia in range(5):
            for ib in range(ia + 1, 5):
                a, b = int(top[ia]), int(top[ib])
                dis = ANS[a] != ANS[b]
                sw = (ANS == ANS[b][None, :]) & dis[None, :]          # j sides with b where a and b differ
                delta = sw * (Xi[b] - Xi[a])[None, :] * w[None, :]     # change in team correctness
                gc = delta[:, cal].sum(1); gt = delta[:, test].sum(1) / w[test].sum() * 1000
                cand = np.ones(m, bool); cand[[a, b]] = False
                neg = np.where(cand, 0.0, -np.inf)
                pick = {"ACC": int(np.argmax(acc_cal + neg)), "ENS": int(np.argmax(gc + acc_cal * 1e-6 + neg)),
                        "FAM": int(np.argmax(acc_cal + np.where(cand & ~np.isin(org, org[[a, b]]), 0.0, -np.inf)))}
                row.append([gt[pick["ACC"]], gt[pick["ENS"]], gt[pick["FAM"]], gt[cand].mean(), gt[cand].max()])
        out.append(np.mean(row, 0))
    return np.array(out)


def vote_summary(V, Vb):
    r = {n: k for k, n in enumerate(VOTE_RULES)}
    c = lambda Z: {**{n: Z[:, r[n]] for n in VOTE_RULES}, "ENS-ACC": Z[:, r["ENS"]] - Z[:, r["ACC"]],
                   "FAM-ACC": Z[:, r["FAM"]] - Z[:, r["ACC"]]}
    return summarise(c(V), c(Vb))


# ---------------------------------------------------------------- driver
def analyse(D, quick=False):
    X, sidx, org = D["X"], D["sidx"], D["org"]
    R, B, W, WR = (30, 30, 4, 8) if quick else (200, 200, 30, 20)
    m = X.shape[0]
    out = {"data": D["info"], "accuracy_by_rank": [round(float(a), 4) for a in X.mean(1)],
           "org_by_rank": [int(o) for o in org], "settings": {"splits": R, "bootstrap": B, "null_worlds": W, "null_splits": WR, "seed": SEED}}
    P1 = null_probs(D, per_domain=False); P2 = null_probs(D, per_domain=True)
    bad = suspect_items(X, D["ANS"])
    out["label_suspect_items"] = {"open": int((bad & D["is_open"]).sum()), "choice": int((bad & ~D["is_open"]).sum())}
    views = {"all": np.ones(X.shape[1], bool), "open": D["is_open"], "open_clean": D["is_open"] & ~bad,
             "choice": ~D["is_open"]}
    out["ladder"] = {}
    for name, mask in views.items():
        cols = np.flatnonzero(mask)
        if len(cols) < 200:
            continue
        Xv, sv = X[:, cols], sidx[cols]
        G, P, RK = run_ladder(Xv, sv, org, R, SEED)
        Gb, _, _ = run_ladder(Xv, sv, org, B, SEED + 1, boot=True)
        out["ladder"][name] = {"items": int(len(cols)), "finds_per_1000_test_items": summarise(contrasts(G), contrasts(Gb)),
                               "picks": upsets(G, P, RK, m),
                               "one_ability_world": null_contrasts(P1, sidx, org, W, WR, SEED + 2, cols=cols),
                               "one_ability_per_domain_world": null_contrasts(P2, sidx, org, W, WR, SEED + 3, cols=cols),
                               "weak_reach": weak_reach(Xv, P2[:, cols], W, SEED + 4)}
    out["ladder_by_domain"] = {}
    for d, dn in enumerate(D["dom_names"]):
        cols = np.flatnonzero(D["dom"] == d)
        if len(cols) < 200:
            continue
        G, P, RK = run_ladder(X[:, cols], sidx[cols], org, R, SEED + 30 + d)
        Gb, _, _ = run_ladder(X[:, cols], sidx[cols], org, B, SEED + 60 + d, boot=True)
        out["ladder_by_domain"][dn] = {"items": int(len(cols)), "open": bool(D["is_open"][cols[0]]),
                                       "finds_per_1000_test_items": summarise(contrasts(G), contrasts(Gb)),
                                       "picks": upsets(G, P, RK, m)}
    out["predictability"] = {}
    for name, mask in views.items():
        cols = np.flatnonzero(mask)
        if len(cols) >= 200:
            out["predictability"][name] = predictability_block(
                X, sidx, org, R, B, max(W // 2, 4), SEED + 100,
                {"one_ability_world": P1, "one_ability_per_domain_world": P2}, cols)
    out["rescue"] = {name: rescue(X, np.flatnonzero(mask)) for name, mask in views.items() if mask.sum() >= 200}
    out["rescue_by_domain"] = {dn: rescue(X, np.flatnonzero(D["dom"] == d)) for d, dn in enumerate(D["dom_names"])
                               if (D["dom"] == d).sum() >= 200}
    out["learning_curve"] = {}
    for n_cal in (100, 200, 400, 800, 1600, 3200):
        if n_cal > 0.8 * X.shape[1]:
            continue
        G, _, _ = run_ladder(X, sidx, org, R, SEED + 10 + n_cal, n_cal=n_cal)
        c = contrasts(G)
        out["learning_curve"][str(n_cal)] = {k: round(float(c[k].mean()), 3) for k in ("RES-ACC", "DOM-ACC", "RES-DOM", "ACC", "ORACLE")}
        out["learning_curve"][str(n_cal)]["one_ability_per_domain_world_RES-ACC"] = \
            null_contrasts(P2, sidx, org, max(W // 3, 3), max(WR // 2, 5), SEED + 20 + n_cal, n_cal=n_cal)["RES-ACC"]
    out["family"] = family_effect(X, org, 50 if quick else 300, SEED + 5)
    # Analyses that compare answers use only the scenarios in which at least
    # eight of the ten best members have 90% or more of their answers readable,
    # and only the members whose answers can be read there.  A view's answer
    # analyses count as valid when two members who are both marked right give
    # the same short answer in at least 95% of cases.
    unread = np.array([[str(v).startswith("?") for v in row] for row in D["ANS"]])
    ok_s = np.array([(unread[:10][:, sidx == k].mean(1) <= 0.10).sum() >= 8 for k in range(len(D["scen"]))])
    readable = ok_s[sidx]
    out["answers"] = {"scenarios": int(len(ok_s)), "scenarios_with_readable_answers": int(ok_s.sum())}
    for name, mask in (("choice", ~D["is_open"]), ("open", D["is_open"])):
        cc = np.flatnonzero(mask & readable)
        if len(cc) < 200:
            continue
        rows = np.flatnonzero(unread[:, cc].mean(1) <= 0.10)
        if len(rows) < 20:
            continue
        Xa, Aa, oa = X[rows], D["ANS"][rows], org[rows]
        chk = answer_checks(Xa, Aa, cc)
        chk.update({"items": int(len(cc)), "members": int(len(rows)),
                    "valid": bool(chk["answers_read_share"] >= 0.90 and (chk["two_right_members_same_answer"] or 0) >= 0.95)})
        out["answers"][name] = chk
        out["agreement_signal" + ("" if name == "choice" else "_open")] = agreement_signal(Xa, Aa, cc)
        out.setdefault("alarm", {})[name] = alarm(Xa, Aa, oa, cc)
        if name == "choice":
            V = vote_ladder(Xa[:, cc], Aa[:, cc], sidx[cc], oa, R, SEED + 7)
            Vb = vote_ladder(Xa[:, cc], Aa[:, cc], sidx[cc], oa, B, SEED + 8, boot=True)
            out["vote_ladder_choice"] = vote_summary(V, Vb)
    out["family_by_view"] = {}
    for name in ("open", "choice"):
        cols = np.flatnonzero(views[name])
        if len(cols) >= 200:
            o2 = np.argsort(-X[:, cols].mean(1), kind="stable")
            out["family_by_view"][name] = family_effect(X[:, cols][o2], org[o2], 50 if quick else 300, SEED + 9)
    out["time_to_find"] = time_to_find(X, D["RT"], sidx, R, SEED + 6)
    return out


if __name__ == "__main__":
    datadir, outpath = sys.argv[1], sys.argv[2]
    D = load(datadir)
    res = analyse(D, quick="--quick" in sys.argv)
    with open(outpath, "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)
    print(json.dumps(res["data"], indent=None)[:600])
