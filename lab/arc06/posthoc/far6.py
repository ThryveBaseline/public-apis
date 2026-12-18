"""ARC-06 post hoc (not registered; written after scoring, before this script was run on any model): do the limits
learned from one outside world (TRI, affine) transfer to outside worlds of a different form?

FAR set: STATIC, HAW, SQR, FIB at 1/4 each, 2000 x 24, p_obs 0.35, seed 991 (used nowhere else):
  SQR  x_t = a x_{t-1}^2 + u_t                  (nonlinear; kind 8)
  FIB  x_t = x_{t-1} + a x_{t-2} + u_t          (second order; kind 9; x_{-2} uniform)
Neither is affine in x_{t-1}, so neither lies in the repair grammar or near TRI, NEGOFF or QUAD. Scored against the
exact oracle for this mixture (enumeration over kind, a and the initial state(s), written here: same logic as
tasks5.oracle5, with STATIC worlds having u = 0). Models: ARC-06's arms (TS, TX, TXR, TXO, TXRO; seeds 0-2) and
TX+rule3, with eval6.py's summary (after positions split by the count of failed repairs).

Written before the run (expectations; FAR_after = after-contradiction excess averaged over SQR and FIB):
  G1: experience transfers in kind, not just in family: TXO FAR_after <= 0.75 x TX FAR_after, and the same for
      TXRO (p 0.6);
  G2: no harm where the evidence is decisive, on FAR too: TXO FAR_after_c3p <= TS FAR_after_c3p + 0.3 (p 0.5);
  G3: visibility without experience again does not help: TXR FAR_after >= 0.9 x TX FAR_after (p 0.7).
python3 -s -B posthoc/far6.py --stats                      (world statistics only, no model)
python3 -s -B posthoc/far6.py <ARC-04b models> <ARC-05 models> <ARC-06 models> > posthoc/far6.json"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import model6  # noqa: E402
import tasks6  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "..", "arc04b"))
import model4b  # noqa: E402
import tasks4b  # noqa: E402
import model, tasks  # noqa: E402

M = 7
NAMES = {0: "static", 1: "haw", 8: "sqr", 9: "fib"}
KINDS = (0, 1, 8, 9)


def step(k, a, x, y, u):
    """One transition; state (x = x_{t-1}, y = x_{t-2}); returns the new (x, y)."""
    if k == 0:
        return x, y
    if k == 1:
        return (a * x + u) % M, x
    if k == 8:
        return (a * x * x + u) % M, x
    return (x + a * y + u) % M, x


def make_far(B, Tn, p_obs, rng):
    tok, xs, info = tasks.haw(B, Tn, p_obs, rng, m=M)
    kind = np.asarray(KINDS)[rng.choice(len(KINDS), size=B)]
    x0 = rng.integers(0, M, B); y0 = rng.integers(0, M, B)
    a = info["a"]; u = info["u"]; obs = info["obs"]
    for i in np.where(kind != 1)[0]:
        if kind[i] == 0:
            u[i] = 0; xs[i] = x0[i]
            continue
        x, y = x0[i], y0[i]
        for t in range(Tn):
            x, y = step(kind[i], a[i], x, y, u[i, t]); xs[i, t] = x
    prev_o = np.full((B, Tn), M); prev_o[:, 1:] = np.where(obs[:, :-1], xs[:, :-1], M)
    info.update(u=u, prev_o=prev_o, kind=kind)
    return u * (M + 1) + prev_o, xs, info


def oracle_far(info):
    u, prev_o = info["u"], info["prev_o"]; B, Tn = u.shape
    hk, ha, hx, hy = [], [], [], []
    for k in KINDS:
        for x in range(M):
            if k == 0:
                hk.append(0); ha.append(1); hx.append(x); hy.append(0); continue
            for a in range(1, M):
                for y in (range(M) if k == 9 else [0]):
                    hk.append(k); ha.append(a); hx.append(x); hy.append(y)
    hk, ha = np.array(hk), np.array(ha); H = len(hk)
    count = {k: (hk == k).sum() for k in KINDS}
    prior = np.array([0.25 / count[k] for k in hk])
    with np.errstate(divide="ignore"):
        logw = np.log(prior)[None].repeat(B, 0)
    x = np.repeat(np.array(hx)[None], B, 0).astype(int); y = np.repeat(np.array(hy)[None], B, 0).astype(int)
    out = np.zeros((B, Tn, M)); allzero = np.ones(B, bool); st = (hk == 0)[None]
    for t in range(Tn):
        o = prev_o[:, t]; seen = o < M
        logw = np.where(seen[:, None] & (x != o[:, None]), -np.inf, logw)
        allzero &= u[:, t] == 0
        ut = u[:, t][:, None]
        nx = np.where(hk[None] == 1, (ha[None] * x + ut) % M,
             np.where(hk[None] == 8, (ha[None] * x * x + ut) % M,
             np.where(hk[None] == 9, (x + ha[None] * y + ut) % M, x)))
        y = np.where(st, y, x); x = nx
        lw = logw + np.where(st, np.where(allzero[:, None], 0.0, -np.inf), -(t + 1) * np.log(M))
        w = np.exp(lw - lw.max(1, keepdims=True)); w /= w.sum(1, keepdims=True)
        np.add.at(out[:, t], (np.repeat(np.arange(B), H), x.ravel()), w.ravel())
    return out


def nll(p, xs):
    return -np.log(np.take_along_axis(p, xs[..., None], -1)[..., 0] + 1e-12)


def mean_or_none(v):
    return float(v.mean()) if v.size else None


def summarise(p, ds):
    xs, kind, bad, cnt = ds["xs"], ds["kind"], ds["bad"], ds["count"]
    ex = nll(p, xs) - nll(ds["orc"], xs); acc = p.argmax(-1) == xs
    r = {"excess": float(ex.mean()), "acc": float(acc.mean())}
    for k in np.unique(kind):
        m = kind == k; n = NAMES[int(k)]
        r["excess_" + n] = float(ex[m].mean()); r["acc_" + n] = float(acc[m].mean())
        if k >= 2:
            e = ex[m][:, 3:]; b = bad[m][:, 3:]; c = cnt[m][:, 3:]
            r[n + "_before"] = mean_or_none(e[~b]); r[n + "_after"] = mean_or_none(e[b])
            r[n + "_share_after"] = float(b.mean())
            for lab, sel in (("c1", c == 1), ("c2", c == 2), ("c3p", c >= 3)):
                r[f"{n}_after_{lab}"] = mean_or_none(e[b & sel])
                r[f"{n}_share_{lab}"] = float((b & sel).sum() / max(b.sum(), 1))
    return r


def build():
    tok, xs, info = make_far(2000, 24, 0.35, np.random.default_rng(991))
    orc = oracle_far(info)
    assert np.allclose(orc.sum(-1), 1) and (np.take_along_axis(orc, xs[..., None], -1) > 0).all()
    F, ctx, flag, bad = tasks4b.record(info)
    R2 = tasks6.record6(info, 2); R3 = tasks6.record6(info, 3)
    return {"tok": tok, "xs": xs, "kind": info["kind"], "orc": orc, "bad": bad, "count": tasks6.contra_count(R2[1]),
            "HAW": (F, ctx, flag), "repair2": R2[:3], "repair3": R3[:3]}


def run(P, cfg, ds, key):
    F, ctx, flag = ds[key]; ps = []
    for i in range(0, len(ds["tok"]), 500):
        sl = slice(i, i + 500)
        lg = model4b.forward(P, ds["tok"][sl], cfg, F[sl], ctx[sl], flag[sl])[0].v.astype(np.float64)
        lg = lg - lg.max(-1, keepdims=True); e = np.exp(lg); ps.append(e / e.sum(-1, keepdims=True))
    return np.concatenate(ps)


ds = build()
if sys.argv[1] == "--stats":
    print(json.dumps({k: v for k, v in summarise(np.full(ds["orc"].shape, 1.0 / M), ds).items() if "share" in k},
                     indent=1))
    sys.exit(0)
d4b, d5, d6 = sys.argv[1:4]
res = {}
for arm in ("TS", "TX", "TXR", "TXO", "TXRO"):
    for s in (0, 1, 2):
        path = os.path.join({"TS": d4b, "TX": d5}.get(arm, d6), f"{arm}_s{s}.npz")
        z = np.load(path); meta = json.loads(str(z["meta"]))
        P = model.init_params(56, meta["D"], meta["L"], 7, 0); ps = model.base_params(P)
        if meta.get("tool") == "repair":
            width = int(meta.get("ctx_dim", 2)); key = f"repair{width}"; cfg, extra = model6.make_cfg(meta["D"], width)
        else:
            key = "HAW"; cfg, extra = model4b.make_cfg(meta["kind"], meta["D"])
        for i, p in enumerate(ps + extra):
            p.v = z[f"p{i}"]
        p = run(P, cfg, ds, key)
        r = summarise(p, ds)
        r["rule3"] = summarise(np.where((ds["count"] >= 3)[..., None], 1.0 / M, p), ds)
        res[f"{arm}_s{s}"] = r


def mean(arm, key, sub=None):
    return float(np.mean([(res[f"{arm}_s{s}"][sub] if sub else res[f"{arm}_s{s}"])[key] for s in (0, 1, 2)]))


summ = {}
for arm in ("TS", "TX", "TXR", "TXO", "TXRO"):
    summ[arm] = {"excess": mean(arm, "excess"),
                 "FAR_after": 0.5 * (mean(arm, "sqr_after") + mean(arm, "fib_after")),
                 "FAR_after_c3p": 0.5 * (mean(arm, "sqr_after_c3p") + mean(arm, "fib_after_c3p"))}
summ["TX+rule3"] = {"excess": mean("TX", "excess", "rule3"),
                    "FAR_after": 0.5 * (mean("TX", "sqr_after", "rule3") + mean("TX", "fib_after", "rule3"))}
v = {"G1": summ["TXO"]["FAR_after"] <= 0.75 * summ["TX"]["FAR_after"]
     and summ["TXRO"]["FAR_after"] <= 0.75 * summ["TX"]["FAR_after"],
     "G2": summ["TXO"]["FAR_after_c3p"] <= summ["TS"]["FAR_after_c3p"] + 0.3,
     "G3": summ["TXR"]["FAR_after"] >= 0.9 * summ["TX"]["FAR_after"]}
print(json.dumps({"per_model": res, "summary": summ, "verdicts": {k: ("held" if x else "failed") for k, x in v.items()}},
                 indent=1))
