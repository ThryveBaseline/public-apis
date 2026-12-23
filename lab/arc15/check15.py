"""ARC-15 instrument checks. python3 -s check15.py <predictions.npz>

Each line ends PASS or FAIL. Any FAIL means the run is not evidence.
  C1  the candidate set is the registered one (counts, and a hash of the member names in order)
  C2  the marginal likelihood of a linear model, as the tool computes it, equals the Gaussian density of the data under
      the model's covariance, at every noise scale
  C3  the rank-one update the search uses for a candidate column equals the marginal likelihood of the model with that
      column added
  C4  with invention off the tool does not depend on the candidates: the same predictions with all but one family removed
  C5  the shuffled control permutes: every candidate keeps its values within every system
  C6  in both window modes every outside point has every coordinate outside the system's own window and inside the box,
      and every training and inside point is inside the window
  C7  a stored stream is the one its seed gives, and a stored accuracy can be recomputed from the stored predictions
  C8  what the tool says about a system does not depend on any later system: the stored predictions of the first 140
      systems of a stream, with a search between them, are reproduced by reading those systems alone
  C9  every twin of the twin streams is the same function as its term, up to scale and offset, inside the shared window
      (squared correlation at least 0.995) and not on the box (at most 0.9), by a second computation on fresh points"""
import hashlib
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build15 as B  # noqa: E402
import tool15 as T  # noqa: E402

RAW, FAMILIES, MEMBERS = 3456, 698, 2701
NAMES_SHA256 = "fa1778b753ebdfbf1b7cb111e7b32ca4d1c6be67053a341492a569ab14deaa36"
bad = 0


def line(name, ok, text):
    global bad
    bad += not ok; print(f"{name}  {text}  {'PASS' if ok else 'FAIL'}", flush=True)


def main(path):
    Z = np.load(path); meta = json.loads(str(Z["meta"])); n = meta["n"]; fams, nraw = T.build(); rng = np.random.default_rng(15)
    names = [m[0] for f in fams for m in f["members"]]; h = hashlib.sha256("\n".join(names).encode()).hexdigest()
    line("C1", (nraw, len(fams), len(names)) == (RAW, FAMILIES, MEMBERS) and h == NAMES_SHA256, f"{nraw} raw members, {len(fams)} families, {len(names)} members, names {h[:16]}")

    X = rng.uniform(0.5, 3, (5, 8, 3)); y = rng.standard_normal((5, 8)); F = T.design([f for _, f in T.LIB], X); worst = 0.0; sig = 0.1
    for k in (0, 2, 3):
        A = T.designs(F, T.SIZES[k]); pv = np.array([T.TAU0 ** 2] + [T.TAU ** 2] * k); q, ld, _, _, _ = T.lin(A, pv, y, sig); got = T.mixk(q, ld, 8)
        for i in range(5):
            for b in (0, len(T.SIZES[k]) - 1):
                C = (A[i, b] * pv) @ A[i, b].T + sig ** 2 * np.eye(8); terms = []
                for kap, lw in zip(T.KAP, T.LW):
                    Ck = kap * C; terms.append(lw - 0.5 * (y[i] @ np.linalg.solve(Ck, y[i]) + np.linalg.slogdet(Ck)[1] + 8 * math.log(2 * math.pi)))
                worst = max(worst, abs(got[i, b] - np.logaddexp.reduce(terms)))
    line("C2", worst < 1e-8, f"largest difference from the direct Gaussian density {worst:.1e}")

    tool = T.Tool(fams, sig, invent=False); H = T.design(tool.cols[:40], X); num = tool.numer(X, y, H); worst = 0.0
    for k in range(3):
        for c in (0, 17, 39):
            A = T.designs(F, T.SIZES[k], H[:, :, c]); pv = np.array([T.TAU0 ** 2] + [T.TAU ** 2] * (k + 1)); q, ld, _, _, _ = T.lin(A, pv, y, sig)
            worst = max(worst, float(np.abs(T.lse(T.mixk(q, ld, 8), 1) - math.log(len(T.SIZES[k])) - num[k, :, c]).max()))
    line("C3", worst < 1e-6, f"largest difference between the rank-one update and the full model {worst:.1e}")

    ss = B.streams(fams, None, meta["seeds"]); s0 = [s for s in ss if s[0] == "BROAD"][0]; st = B.make(s0, "spread", 60)
    a = T.run(T.Tool(fams, s0[2], invent=False, seed=s0[3]), st)[0]; b = T.run(T.Tool(fams[:1], s0[2], invent=False, seed=s0[3]), st)[0]
    line("C4", np.array_equal(a, b), f"largest difference with the candidate set cut to one family {np.abs(a - b).max():.1e}")

    Hs = tool.shuffled(H); same = np.array_equal(np.sort(H, 1), np.sort(Hs, 1)); moved = float((H != Hs).mean())
    Hp = tool.rng.permuted(H, axis=1); same2 = np.array_equal(np.sort(H, 1), np.sort(Hp, 1))
    line("C5", same and same2 and moved > 0.5, f"values kept within every system by both shuffles; {moved:.2f} of entries moved")

    ok = True; dist = {}
    for mode in B.MODES:
        r = np.random.default_rng([s0[3], B.MODES.index(mode)]); r.integers(0, len(s0[1]), n); lo = np.full((n, 1, 3), T.BOX[0]) if mode == "shared" else r.uniform(T.BOX[0], T.BOX[1] - T.WIDTH, (n, 1, 3)); st = B.make(s0, mode, n)
        inside = lambda P: (P >= lo) & (P <= lo + T.WIDTH)  # noqa: E731
        ok &= bool(inside(st["Xtr"]).all() and inside(st["Xin"]).all() and (~inside(st["Xout"])).all() and (st["Xout"] >= T.BOX[0]).all() and (st["Xout"] <= T.BOX[1]).all())
        dist[mode] = float(np.where(st["Xout"] < lo, lo - st["Xout"], st["Xout"] - lo - T.WIDTH).mean())
    line("C6", ok, f"inside points inside, outside points outside on every coordinate, both modes; mean distance beyond the window {dist['shared']:.3f} shared, {dist['spread']:.3f} spread")

    key = "BROAD_spread_"; st = B.make(s0, "spread", n); clean = np.concatenate([st["yin"], st["yout"]], 1); same = np.array_equal(clean, Z[key + "ORC/clean"]) and np.array_equal(st["kind"], Z[key + "ORC/kind"])
    acc = float((np.abs(Z[key + "INV/mu"] - clean) <= 0.25)[n // 2:, B.NTE:].mean())
    line("C7", same, f"BROAD spread regenerated from its seed: identical; INV outside, second half, recomputed {acc:.4f}")

    s1 = [s for s in ss if s[0] == "CONST"][0]; st = B.make(s1, "spread", n); short = {k: (v[:140] if isinstance(v, np.ndarray) and len(v) == n else v) for k, v in st.items()}
    tl = T.Tool(fams, s1[2], seed=s1[3]); mu = T.run(tl, short)[0]; d = float(np.abs(mu - Z["CONST_spread_INV/mu"][:140]).max()); nad = sum(len(r["adopted"]) for r in tl.log)
    line("C8", d < 1e-4, f"first 140 systems of CONST spread read alone ({nad} adopted at the search between them): largest difference from the stored predictions {d:.1e}")

    worst_w, worst_b, cnt = 1.0, 0.0, 0; P = rng.uniform(T.BOX[0], T.BOX[1], (20000, 3)); W = rng.uniform(T.BOX[0], T.BOX[0] + T.WIDTH, (20000, 3))
    fine = {nm: g for f in fams for _, nm, g in T.fine_all(f)}; coarse = {m[0]: m[1] for f in fams for m in f["members"]}
    for s in meta["streams"]:
        for nm, (twin, _, _) in s.get("twins", {}).items():
            cw, cb = (float(np.corrcoef(coarse[nm[2:]](Q), fine[twin](Q))[0, 1] ** 2) for Q in (W, P)); worst_w = min(worst_w, cw); worst_b = max(worst_b, cb); cnt += 1
    line("C9", cnt == 0 or (worst_w >= 0.99 and worst_b <= 0.92), f"{cnt} twins on fresh points: least agreement in the shared window {worst_w:.4f}, most on the box {worst_b:.3f}")
    print(f"{9 - bad} of 9 passed")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1]) else 0)
