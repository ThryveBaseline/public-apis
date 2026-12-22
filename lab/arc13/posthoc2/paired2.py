"""ARC-13 post-hoc 2, addendum. Written after post-hoc 2's results and after an outside review of them, and
labelled so: nothing here was registered. No frozen file is changed and posthoc2.py is used as it stands.

The review would not sign "gains nothing" for a difference of -0.041 on 55 problems, and asked for the paired
changes by problem with the assumptions of any resampling stated. This script replays four arms of post-hoc 2
(nothing muted; each target's table writes suppressed; the control rule's) and, for each target and each muted
arm, compares the same problems of the last quarter one by one:
  wins, ties and losses (a problem's accuracy over positions 3 to 23, muted arm against nothing muted);
  the mean change, which must equal post-hoc 2's committed figure;
  an exact two-sided sign test on the problems that changed;
  a 95% interval from resampling problems with replacement (10,000 draws, generator seed 13).
Both the sign test and the interval treat problems as exchangeable. They are not: the tool learns as it reads,
so a later problem's prediction depends on earlier ones. The figures describe this stream and are no interval
for a fresh stream.

python3 paired2.py <test13.npz> <arc12 blind.py> <blind2 folder> <out.json> <N> <seed of the new blind stream> [workers]"""
import json
import math
import multiprocessing as mp
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import posthoc2 as P2  # noqa: E402
from posthoc2 import B13, T  # noqa: E402


def sign_p(w, l):
    n = w + l
    if not n:
        return 1.0
    k = min(w, l); return min(1.0, 2.0 * sum(math.comb(n, i) for i in range(k + 1)) / 2.0 ** n)


if __name__ == "__main__":
    NPZ, BL, F2, OUT, N, seed = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6]); workers = int(sys.argv[7]) if len(sys.argv) > 7 else 3
    z = np.load(NPZ, allow_pickle=True); meta = json.loads(str(z["meta"])); cls = meta["classes"]; old = json.load(open(os.path.join(HERE, "posthoc2.json")))
    blind, _, tabs1 = B13.load_blind(BL, None, 20, "b", []); blind2, _, _ = B13.load_blind(BL, F2, 40, "n", tabs1)
    kinds = (0, 1) + tuple(blind2); tok, xs, info, _ = B13.gen(N * (len(blind2) + 2) // (len(blind) + 2), kinds, seed, oracle=False)
    u, po, kind = info["u"], info["prev_o"], info["kind"]; names = {int(k): T.NAMES[int(k)] for k in kinds}; B = len(xs)
    assert (xs == z["BLIND2/xs"]).all() and (kind == z["BLIND2/kind"]).all(), "the regenerated stream is not the stored one"
    cl = {k: cls[names[k]]["class"] for k in kinds}; targets = [k for k in kinds if cl[k] == "outside_one"]
    beyond = [k for k in kinds if cl[k] not in ("grammar", "language", "outside_one")]; first = [k for k in beyond if cls[names[k]].get("first_order")]
    control = max(first, key=lambda k: (int((kind == k).sum()), -k)); assert names[control] == old["control"] and [names[k] for k in targets] == old["targets"]
    arms = [("BASE", np.zeros(B, bool))] + [("MUTE-" + names[k], kind == k) for k in targets] + [("MUTE-CONTROL", kind == control)]
    with mp.get_context("fork").Pool(workers) as pool:
        got = {g[0]: g[1] for g in pool.map(P2.replay, [(n, u, po, m) for n, m in arms], chunksize=1)}
    d = float(np.abs(got["BASE"] - z["BLIND2/p_FULL"].astype(float)).max()); last = np.arange(B) >= B - B // 4
    acc = {n: (p.argmax(-1) == xs)[:, 3:].mean(1) for n, p in got.items()}; rng = np.random.default_rng(13); res = {"replay_largest_difference": d, "pairs": {}}
    print(f"BASE replay: largest difference from the stored predictions {d:.1e}")
    print("\nlast quarter, the same problems in both arms; change = muted arm minus nothing muted, by problem")
    print(f"   {'target':<14}{'writes suppressed':<22}{'problems':>9}{'wins':>6}{'ties':>6}{'losses':>8}{'mean change':>13}{'committed':>11}{'sign test p':>13}   95% interval by resampling problems")
    for k in targets:
        s = np.where((kind == k) & last)[0]
        for name in got:
            if name == "BASE":
                continue
            df = acc[name][s] - acc["BASE"][s]; w, t, l = int((df > 0).sum()), int((df == 0).sum()), int((df < 0).sum()); mean = float(df.mean())
            com = old["arms"][name][names[k]]["last"][0] - old["arms"]["BASE"][names[k]]["last"][0]
            bs = np.sort(df[rng.integers(0, len(df), (10000, len(df)))].mean(1)); lo, hi = float(bs[249]), float(bs[9749]); p = sign_p(w, l)
            res["pairs"][f"{names[k]} | {name}"] = {"problems": len(s), "wins": w, "ties": t, "losses": l, "mean_change": mean, "committed_change": com, "sign_test_p": p, "interval": [lo, hi],
                                                 "changes": [round(float(v), 4) for v in df]}
            print(f"   {names[k][4:]:<14}{name[5:]:<22}{len(s):>9}{w:>6}{t:>6}{l:>8}{mean:>+13.5f}{com:>+11.5f}{p:>13.4f}   {lo:+.3f} to {hi:+.3f}")
    json.dump(res, open(OUT, "w"), indent=1)
    print("\nBoth the sign test and the interval treat problems as exchangeable, which they are not: the tool learns as it reads.")
