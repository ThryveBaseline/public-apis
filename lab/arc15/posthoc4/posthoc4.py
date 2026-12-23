"""ARC-15 post-hoc 4: the tool's random generator replayed the stream's in the shared mode. Not registered.

    python3 -s posthoc4.py <predictions.npz> <INV or NULL> <stream>

What was found (by a review of the next experiment's code, 2026-12-23). `build15.py` seeds the tool with the
stream's seed, and draws a stream from `default_rng([seed, mode])` with mode 0 for `shared`. numpy gives
`default_rng(seed)` and `default_rng([seed, 0])` the same state. So in the shared mode the tool's generator, which
it uses only for shuffles (the shuffled twin of a search, and the rows of the control arm NULL), repeats the draws
that made the stream. The first lines printed show this directly.

This script runs one arm of the registered tool on one registered stream in the shared mode with one thing
changed: the tool's generator is seeded `[seed, 15]`, which is no stream's. The tool's code is not changed; the
seed is an argument of its constructor. It prints the searches, and the hit rates beside the stored ones, scored
as the registered analysis scores them (within 0.25 of the clean value, second half of the stream).
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE) if os.path.basename(HERE) == "posthoc4" else HERE)
import build15 as B  # noqa: E402
import tool15 as T  # noqa: E402

TOL = 0.25

if __name__ == "__main__":
    Z = np.load(sys.argv[1]); arm = sys.argv[2]; sname = sys.argv[3]; mode = "shared"
    meta = json.loads(str(Z["meta"])); n, M = meta["n"], meta["nte"]; fams, _ = T.build(); blind = os.path.join(os.path.dirname(HERE) if os.path.basename(HERE) == "posthoc4" else HERE, "blind"); blind = blind if os.path.isdir(blind) else None
    ss = B.streams(fams, blind, meta["seeds"]); stream = [s for s in ss if s[0] == sname][0]; nm, kinds, sig, seed = stream; st = B.make(stream, mode, n)
    a, b, c = np.random.default_rng(seed).random(4), np.random.default_rng([seed, 0]).random(4), np.random.default_rng([seed, 15]).random(4)
    print(f"== {sname} {mode}, arm {arm}; stream seed {seed}")
    print(f"   first draws: default_rng(seed) {np.round(a, 6).tolist()}; default_rng([seed, 0]) {np.round(b, 6).tolist()}; equal: {bool(np.array_equal(a, b))}; default_rng([seed, 15]) differs: {not np.array_equal(a, c)}")
    u = np.random.default_rng(seed).random((n * B.NTR * 3,)); x = ((st["Xtr"] - T.BOX[0]) / T.WIDTH).ravel(); same = int(np.isin(np.round(u, 12), np.round(x, 12)).sum())
    print(f"   of the first {len(u)} draws of a generator seeded as the registered tool was, {same} are training inputs of this stream (as shares of the window's side)")
    tool = T.Tool(fams, sig, seed=[seed, 15], **({"null": True} if arm == "NULL" else {})); mu, lp, wad, top = T.run(tool, st)
    key = f"{sname}_{mode}_"; clean = np.concatenate([st["yin"], st["yout"]], 1); half = np.arange(n) >= n // 2; kind = st["kind"]
    print(f"   regenerated stream equals the stored one: {bool(np.array_equal(kind, Z[key + 'ORC/kind'])) and float(np.abs(clean - Z[key + 'ORC/clean']).max()) < 1e-9}")
    print(f"   largest difference from the stored predictions of this arm: {float(np.abs(mu.astype(np.float32) - Z[key + arm + '/mu']).max()):.3g}")
    old = json.loads(str(Z[key + arm + "/log"])); fmt = lambda log: [(r["at"], [(x[0], list(x[5])[0] if x[5] else x[1], x[2], x[3]) for x in r["adopted"]]) for r in log if r["adopted"]]  # noqa: E731
    print(f"   adopted, this run (search, [kind, member, evidence, best shuffled]): {fmt(tool.log)}")
    print(f"   adopted, stored run: {fmt(old)}")
    names = lambda log: sorted((r["at"], x[1]) for r in log for x in r["adopted"])  # noqa: E731
    best = lambda log: max([r["best"][2] for r in log if r["best"]], default=float("nan"))  # noqa: E731
    print(f"   same terms at the same searches: {names(tool.log) == names(old)}; best evidence of any search, this run {best(tool.log)}, stored {best(old)}; best shuffled twin, this run {max([r['best'][3] for r in tool.log if r['best']], default=float('nan'))}, stored {max([r['best'][3] for r in old if r['best']], default=float('nan'))}")
    hit = np.abs(mu - clean) <= TOL; h0 = np.abs(Z[key + arm + "/mu"] - clean) <= TOL
    for nm_, sel in [(nm_, (kind == i) & half) for i, nm_ in enumerate(st["names"])] + [("every system", half)]:
        print(f"     {nm_:30s} systems {int(sel.sum()):3d} | this run {hit[sel][:, :M].mean():.3f} {hit[sel][:, M:].mean():.3f} | stored {h0[sel][:, :M].mean():.3f} {h0[sel][:, M:].mean():.3f}")
    print(f"RESULT {sname} {arm} adopted {sum(len(r['adopted']) for r in tool.log)} stored {sum(len(r['adopted']) for r in old)} same_terms {names(tool.log) == names(old)} out {hit[half][:, M:].mean():.4f} stored_out {h0[half][:, M:].mean():.4f} best {best(tool.log)} stored_best {best(old)}")
