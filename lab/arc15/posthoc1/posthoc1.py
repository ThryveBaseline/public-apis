"""ARC-15 post-hoc 1: can one adopted class hold a stand-in for a term? Not registered.

    python3 -s posthoc1.py <predictions.npz> <blind folder>

Part A reads the stored predictions of the registered run and splits a kind's systems (second half of the stream)
by the number of library features the system has of its own: 0, 1 or 2. Nothing is run again; the streams are
regenerated from their seeds only to recover that number, and the regenerated kinds and clean responses are
compared with the stored ones first.

Part B uses no prediction. For a true term h and a stand-in g it draws systems as the generator does,
y = sum_j c_j f_j + c h with 0, 1 or 2 library features f_j, and fits y on the reference sample of the box, without
noise, by a constant, g and at most two library features (every choice of them), which is all one adopted class
may use. It reports what is left over, in the units of the response, where a hit is an error of at most 0.25.
"""
import itertools
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE) if os.path.basename(HERE) == "posthoc1" else HERE)
import build15 as B  # noqa: E402
import tool15 as T  # noqa: E402

TOL = 0.25
PART_A = [("NOISElo", "spread"), ("NOISElo", "shared"), ("CONST", "spread"), ("CONST", "shared"), ("BLINDe", "shared"), ("BLINDe", "spread")]
x1, x2, x3 = (lambda x: x[..., 0]), (lambda x: x[..., 1]), (lambda x: x[..., 2])
PART_B = [
    ("sin(3.3 x3) by x3 cos(2.652 x3)   [adopted at noise 0.03, windows spread]", lambda x: np.sin(3.3 * x3(x)), lambda x: x3(x) * np.cos(2.652 * x3(x))),
    ("sin(3.3 x3) by sin(3.291 x3)      [adopted in CONST, windows spread]", lambda x: np.sin(3.3 * x3(x)), lambda x: np.sin(3.291 * x3(x))),
    ("max(x1-x2, 0) by |x1-x2|          [a candidate; never the best adopted member]", lambda x: np.maximum(x1(x) - x2(x), 0), lambda x: np.abs(x1(x) - x2(x))),
    ("max(x1-x2, 0) by x1 exp(-2.412 x2/x1)   [adopted, shared window]", lambda x: np.maximum(x1(x) - x2(x), 0), lambda x: x1(x) * np.exp(-2.412 * x2(x) / x1(x))),
    ("max(x1-x2, 0) by x1 |x1-x2|       [adopted, windows spread]", lambda x: np.maximum(x1(x) - x2(x), 0), lambda x: x1(x) * np.abs(x1(x) - x2(x))),
]


def part_a(path, blind):
    Z = np.load(path); meta = json.loads(str(Z["meta"])); n, M = meta["n"], meta["nte"]; half = np.arange(n) >= n // 2
    fams, _ = T.build(); ss = {s[0]: s for s in B.streams(fams, blind, meta["seeds"])}
    print("A. hit rate inside / outside by the number of library features a system has of its own (second half)")
    for sname, mode in PART_A:
        if sname not in ss:
            continue
        st = B.make(ss[sname], mode, n); key = f"{sname}_{mode}_"; kind = Z[key + "ORC/kind"]; clean = Z[key + "ORC/clean"]
        same = bool(np.array_equal(kind, st["kind"])) and float(np.abs(clean - np.concatenate([st["yin"], st["yout"]], 1)).max()) < 1e-9
        k = np.array([len(f[0]) for f in st["feats"]]); arms = [a for a in ("BASE", "BIG", "INV", "GIVEN", "ORC") if key + a + "/mu" in Z.files]
        print(f"  == {sname} {mode}: regenerated stream equals the stored one: {same}")
        for i, nm in enumerate(st["names"]):
            if ss[sname][1][i]["cls"] == "language":
                continue
            for kk in (0, 1, 2):
                sel = (kind == i) & half & (k == kk); cells = []
                for a in arms:
                    hit = np.abs(Z[key + a + "/mu"][sel] - clean[sel]) <= TOL
                    cells.append(f"{a} {hit[:, :M].mean():.3f} {hit[:, M:].mean():.3f}" if sel.sum() else f"{a} - -")
                print(f"     {nm:32s} features {kk}: systems {int(sel.sum()):3d} | " + " | ".join(cells))


def left_over(h, g, draws=300, seed=0):
    R = T.REF; libf = [f for _, f in T.LIB]; L = np.stack([f(R) for f in libf], 1); hs = T.scaled(h)(R); gs = T.scaled(g)(R); one = np.ones(len(R))
    subsets = [s for kk in range(3) for s in itertools.combinations(range(9), kk)]; rng = np.random.default_rng(seed); out = {}
    P = []
    for s in subsets:  # projector onto the span of a constant, the stand-in and the chosen library features
        Q = np.linalg.qr(np.column_stack([one, gs] + [L[:, j] for j in s]))[0]; P.append(Q)
    Qall = np.linalg.qr(np.column_stack([one, gs, L]))[0]
    for kk in (0, 1, 2):
        best, full = [], []
        for _ in range(draws):
            js = rng.choice(9, kk, replace=False); cs = rng.uniform(0.5, 2, kk + 1) * rng.choice([-1, 1], kk + 1)
            y = sum(cs[a] * L[:, j] for a, j in enumerate(js)) + cs[-1] * hs
            best.append(min(float(np.sqrt(np.mean((y - Q @ (Q.T @ y)) ** 2))) for Q in P)); full.append(float(np.sqrt(np.mean((y - Qall @ (Qall.T @ y)) ** 2))))
        best = np.array(best); out[kk] = (float(np.median(best)), float(np.mean(best <= 0.05)), float(np.mean(best <= TOL)), float(np.median(full)))
    return out


def part_b():
    print("\nB. what one class leaves over: root mean square error on the box, without noise, of the best fit by a constant, the stand-in and at most two library features")
    print("   (median over 300 drawn systems; share of systems left with at most 0.05; share with at most 0.25; and the median when every library feature may be used)")
    for label, h, g in PART_B:
        o = left_over(h, g)
        print(f"   {label}")
        for kk in (0, 1, 2):
            print(f"      features {kk}: median {o[kk][0]:.3f} | at most 0.05: {o[kk][1]:.2f} | at most 0.25: {o[kk][2]:.2f} | whole library: {o[kk][3]:.3f}")


if __name__ == "__main__":
    part_a(sys.argv[1], sys.argv[2])
    part_b()
