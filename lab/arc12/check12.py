"""ARC-12 checks. python3 -s check12.py <predictions.npz> [reach.json]

1. The ladder with one growth is ARC-08's LAZY tool. The world generator and the oracle reproduce ARC-08's.
2. The trajectory filter equals a dense reference filter (posterior over law x state), with and without restart.
3. The flat prior is a probability distribution with equal mass on every rung.
4. Feedback timing: what the ladder and the flat tool publish at or before a cut does not depend on later tokens.
5. Inside its library the ladder is never spent, and never climbs past the rung that holds the true law
   (designed worlds; with reach.json, also every blind world that lies wholly within reach).
6. Where a sequence has no second growth, the ladder systems are ARC-10's systems (to single-precision rounding:
   the two tools agree to 1e-15, which can move the last bit of a stored input).
7. On revealed positions every restarted segment of G12P is within ln 2 of the better member.
8. The evidence weighting equals a direct loop written here (equal start, restart at each growth)."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tool12 as T  # noqa: E402
import analyse12 as A  # noqa: E402
from tool12 import tasks8  # noqa: E402

M = 7
OK = []


def check(name, cond, note=""):
    OK.append(bool(cond)); print(f"{'ok  ' if cond else 'FAIL'}  {name} {note}", flush=True)


def dense(L, u, prev_o, restart=False, prior=None, lib=T.LIB):
    """Reference: the posterior over (law, state), pushed through the transition one position at a time."""
    B, Tn = u.shape; H = len(L); NS, S, xs_ = T.tables(L, lib); second = S > M
    pr = np.full(H, 1.0 / H) if prior is None else prior
    out = np.zeros((B, Tn, M)); AL = np.zeros((B, Tn), bool)
    for b in range(B):
        post = np.repeat(pr[:, None] / S, S, 1); alive = True
        for t in range(Tn):
            o = prev_o[b, t]
            if o < M:
                new = post * (xs_[None] == o)
                if new.sum() <= 0:
                    alive = False
                    if not restart:
                        break
                    new = np.repeat(pr[:, None], S, 1) * (xs_[None] == o)
                post = new / new.sum()
            nxt = np.zeros_like(post)
            np.add.at(nxt, (np.repeat(np.arange(H), S), NS[u[b, t]].ravel()), post.ravel())
            post = nxt
            out[b, t] = post.reshape(H, M, M).sum((0, 2)) if second else post.sum(0)
            AL[b, t] = alive
    return out, AL


if __name__ == "__main__":
    Z = np.load(sys.argv[1]); meta = json.loads(str(Z["meta"])); names = meta["names"]; rng = np.random.default_rng(12)
    # 1
    tok8, xs8, i8 = tasks8.mix8(400, 24, 0.35, np.random.default_rng(7), (0, 1, 8, 9)); tok, xs, info = T.mix12(400, 24, 0.35, np.random.default_rng(7), (0, 1, 8, 9))
    check("1. the generator reproduces ARC-08's", (tok == tok8).all() and (xs == xs8).all())
    d = abs(tasks8.oracle8(i8, (0, 1, 8, 9)) - T.oracle12(info, (0, 1, 8, 9))).max(); check("1. the oracle reproduces ARC-08's", d < 1e-12, f"(largest difference {d:.1e})")
    u, po = info["u"], info["prev_o"]; pl, grown, _ = tasks8.lazy_tool(info); p1, r1, s1, _ = T.ladder(u, po, top=1)
    d = abs(pl - p1).max(); check("1. the ladder with one growth is the LAZY tool", d < 1e-12 and ((r1 == 1) == grown).all(), f"(largest difference {d:.1e})")
    # 2
    worst = 0.0
    for lib, r, restart, n in ((("y", "x2"), 2, False, 40), (("y", "x2"), 3, True, 12), (T.LIB, 2, False, 24), (("xy", "ux"), 3, True, 12), (T.LIB, 1, True, 60), (T.LIB, 0, False, 60)):
        L = T.rung_laws(r, lib); pr = T.rung_prior(r, lib); sel = rng.choice(400, n, replace=False)
        a, al, _ = T.filt(L, u[sel], po[sel], restart=restart, prior=pr, lib=lib); b, bl = dense(L, u[sel], po[sel], restart=restart, prior=pr, lib=lib)
        worst = max(worst, abs(a - b).max()); assert (al == bl).all()
    check("2. the trajectory filter equals the dense filter", worst < 1e-12, f"(largest difference {worst:.1e}; six cases, with and without restart)")
    # 3
    pri = [T.rung_prior(r) / (T.TOP + 1) for r in range(T.TOP + 1)]
    check("3. the flat prior sums to 1 with equal mass on every rung", abs(sum(p.sum() for p in pri) - 1) < 1e-12 and all(abs(p.sum() - 0.25) < 1e-12 for p in pri),
          f"(laws per rung {[len(p) for p in pri]})")
    # 4
    moved = 0; worst = 0.0; ok = True
    for sn in ("FAR", "TWO", "BEYOND"):
        tk = Z[f"{sn}/tok"][:150].astype(int); uu, pp = tk // (M + 1), tk % (M + 1); cut = rng.integers(2, 22, len(tk))
        u2, p2 = uu.copy(), pp.copy()
        for i, c in enumerate(cut):
            u2[i, c + 1:] = rng.integers(0, M, 23 - c); p2[i, c + 1:] = rng.integers(0, M + 1, 23 - c)
        a = T.ladder(uu, pp); b = T.ladder(u2, p2); m = np.arange(24)[None] <= cut[:, None]
        worst = max(worst, abs(a[0] - b[0])[m].max()); ok &= (a[1][m] == b[1][m]).all() and (a[2][m] == b[2][m]).all(); moved += int((abs(a[0] - b[0]).max((1, 2)) > 0).sum())
        fa = T.flat(uu[:30], pp[:30]); fb = T.flat(u2[:30], p2[:30])
        worst = max(worst, abs(fa[0] - fb[0])[m[:30]].max()); ok &= (fa[1][m[:30]] == fb[1][m[:30]]).all()
    check("4. tools at or before a cut do not depend on later tokens", ok and worst == 0, f"(largest change {worst:.1e}; {moved} of 450 sequences changed after the cut)")
    # 5
    reach = {"static": 0, "haw": 0, "shift": 0, "neg": 0, "dbl": 0, "tri": 1, "negoff": 1, "quad": 1, "sqr": 2, "fib": 2, "lag": 2, "sql": 2, "prod": 2, "mix": 3}
    if len(sys.argv) > 2:
        for nm, v in json.load(open(sys.argv[2])).items():
            if v["kind"] >= 20 and v["class"] == "within":
                reach[nm] = max(int(r) for r, n in v["instances_by_rung"].items() if r != "beyond" and n > 0)
    bad = []; seen = {}
    for sn in meta["sets"]:
        st = np.where(Z[f"{sn}/spent"], 4, Z[f"{sn}/rung"]); kind = Z[f"{sn}/kind"]
        for q in np.unique(kind):
            nm = names[str(int(q))]; top = int(st[kind == q].max()); seen[f"{sn}/{nm}"] = top
            if nm in reach and top > reach[nm] and sn != "ID":
                bad.append((sn, nm, top))
    check("5. inside the library the ladder never climbs past the true law's rung", not bad, f"(highest state by kind: {seen})")
    # 6, 7
    worst6 = 0.0; worst7 = -np.inf
    for k in range(3):
        for sn in meta["sets"]:
            g = lambda key: Z[f"{sn}/{key}"]
            xs_ = g("xs").astype(int); obs = g("obs"); rung = g("rung").astype(int); second = (rung >= 2).any(1)
            G, G12, P = (g(f"p_{n}_s{k}").astype(float) for n in ("G", "G12", "P"))
            if (~second).any():
                worst6 = max(worst6, float(abs(G[~second] - G12[~second]).max()))
            st = A.starts(rung); mixp, _ = A.mixture([G12, P], xs_, obs, st)
            if (~second).any():
                grown = g("grown"); sl = A.starts(grown); sl[:, 0] = grown[:, 0]
                ref, _ = A.mixture([G, P], xs_, obs, sl); worst6 = max(worst6, float(abs(mixp[~second] - ref[~second]).max()))
            seg = np.cumsum(st, 1); lm, l1, l2 = (np.where(obs, A.nll(p, xs_), 0.0) for p in (mixp, G12, P))
            for s in range(int(seg.max()) + 1):
                msk = seg == s
                worst7 = max(worst7, float(((lm * msk).sum(1) - np.minimum((l1 * msk).sum(1), (l2 * msk).sum(1))).max()))
    # 8
    worst8 = 0.0
    for sn in ("FAR", "TWO", "BEYOND"):
        g = lambda key: Z[f"{sn}/{key}"][:200]
        xs_ = g("xs").astype(int); obs = g("obs"); st = A.starts(g("rung").astype(int)); ps = [g("p_G12_s0").astype(float), g("p_P_s0").astype(float)]
        ref = np.zeros(ps[0].shape)
        for i in range(len(xs_)):
            w = np.array([0.5, 0.5])
            for t in range(24):
                if st[i, t]:
                    w = np.array([0.5, 0.5])
                ref[i, t] = w[0] * ps[0][i, t] + w[1] * ps[1][i, t]
                if obs[i, t]:
                    w = w * np.array([p[i, t, xs_[i, t]] + 1e-12 for p in ps]); w = w / w.sum()
        worst8 = max(worst8, float(abs(A.mixture(ps, xs_, obs, st)[0] - ref).max()))
    check("6. no second growth: G12 = G and G12P = GP_RESET", worst6 < 1e-5, f"(largest difference {worst6:.1e})")
    check("7. every segment of G12P within ln 2 of the better member, revealed positions", worst7 <= np.log(2) + 1e-6, f"(largest excess {worst7:.4f}; ln 2 = 0.6931)")
    check("8. the evidence weighting equals a direct loop", worst8 < 1e-9, f"(largest difference {worst8:.1e}; 600 sequences)")
    print(f"\n{sum(OK)} of {len(OK)} checks passed"); sys.exit(0 if all(OK) else 1)
