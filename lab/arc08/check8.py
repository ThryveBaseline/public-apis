"""ARC-08 pre-run checks. python3 -s -B check8.py
1. oracle8 equals tasks4.oracle4 (STATIC/HAW/SHIFT) and tasks5.oracle5 (NOVEL and OUT kinds) on the same sequences.
2. oracle8 is a distribution giving the true state positive probability, on FAR (STATIC/HAW/SQR/FIB) and on the
   LXS training mixture (STATIC/HAW/SHIFT/SQR).
3. The LAZY tool never grows on worlds its grammar covers (kinds 0-4); its predictive gives the true state positive
   probability at every position of those worlds, and at every position from growth on in every affine world
   (kinds 0-7). Before growth on affine worlds outside the grammar, the share of positions where it gives the truth
   probability 0 is reported (the cost of waiting for the grammar to be refuted).
4. On SQR and FIB worlds it grows, and the share of sequences that grow is reported per kind."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tasks8  # noqa: E402
import tasks5, tasks4  # noqa: E402

res = {}
tok, xs, info = tasks4.mix3(800, 24, 0.35, np.random.default_rng(1))
res["1_vs_oracle4"] = float(np.abs(tasks8.oracle8(info, (0, 1, 2)) - tasks4.oracle4(info)).max())
for kinds in ((0, 1, 3, 4), (0, 1, 6, 7), (0, 1, 5)):
    tok, xs, info = tasks5.mix5(800, 24, 0.35, np.random.default_rng(2), kinds)
    res[f"1_vs_oracle5_{kinds}"] = float(np.abs(tasks8.oracle8(info, kinds) - tasks5.oracle5(info, kinds)).max())
for name, kinds, p in (("FAR", (0, 1, 8, 9), None), ("LXS", (0, 1, 2, 8), (0.3, 0.3, 0.3, 0.1))):
    tok, xs, info = tasks8.mix8(1500, 24, 0.35, np.random.default_rng(3), kinds, p)
    o = tasks8.oracle8(info, kinds, p)
    res[f"2_{name}_sums"] = float(np.abs(o.sum(-1) - 1).max())
    res[f"2_{name}_true_min"] = float(np.take_along_axis(o, xs[..., None], -1).min())
tok, xs, info = tasks8.mix8(3000, 24, 0.35, np.random.default_rng(4), tuple(range(10)))
pred, grown, cost = tasks8.lazy_tool(info)
k = info["kind"]; ptrue = np.take_along_axis(pred, xs[..., None], -1)[..., 0]
g = grown.any(1)
res["3_grown_share_by_kind"] = {tasks8.NAMES[int(kk)]: float(g[k == kk].mean()) for kk in range(10)}
ing = (k <= 4)[:, None] & np.ones_like(grown)
after = (k <= 7)[:, None] & grown
res["3_in_grammar_true_prob_min"] = float(ptrue[ing].min())
res["3_affine_after_growth_true_prob_min"] = float(ptrue[after].min())
res["3_affine_outside_grammar_before_growth_zero_share"] = float((ptrue[((k >= 5) & (k <= 7))[:, None] & ~grown] <= 0).mean())
res["3_in_grammar_grown"] = int(g[k <= 4].sum())
res["4_cost"] = cost
print(json.dumps(res, indent=1))
