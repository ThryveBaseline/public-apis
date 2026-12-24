"""scratch (nothing registered): for each one-input dataset of ARC-18 (all seen now), write what a forecaster standing at the
end of a shared window would have: the first N observations of up to 10 subjects in the file's own units, the fleet's
mean at each window position, and the range of the input over which predictions are wanted. No later observation is written.
  python3 -s -B windows.py <repo lab dir> <results/one> <data/one> <out dir>"""
import json, os, sys
import numpy as np
LAB = sys.argv[1]; sys.path.insert(0, os.path.join(LAB, "arc18")); sys.path.insert(1, os.path.join(LAB, "arc17"))
import real17 as R
res, data, out = sys.argv[2:5]; os.makedirs(out, exist_ok=True)
pool = json.load(open(os.path.join(res, "pool.json"))); index = []
for c in pool["candidates"]:
    path = os.path.join(data, f"{c['package']}__{c['item']}.csv"); subj = R.load(path, c["id"], c["x"], c["y"]); N, keep = R.plan(subj)
    allx = np.concatenate([subj[k][:, 0] for k in keep]); logx = bool(allx.min() > 0 and allx.max() / allx.min() >= 50)
    W = np.array([subj[k][:N] for k in keep]); rng = np.random.default_rng(19); show = sorted(rng.choice(len(keep), min(10, len(keep)), replace=False).tolist())
    g = lambda v: f"{v:.6g}"
    lines = [f"subjects in the fleet: {len(keep)}; observations known for each: its first {N}",
             f"input: lowest value in the whole record {g(allx.min())}, highest {g(allx.max())}; the known observations end at about {g(float(np.median(W[:, -1, 0])))} (median over subjects; from {g(W[:, -1, 0].min())} to {g(W[:, -1, 0].max())})",
             f"scale used for u: {'logarithmic' if logx else 'linear'} in the input, u = 0 at {g(allx.min())} and u = 1 at {g(allx.max())}; the known observations end at about u = {g(float(np.median((np.log(W[:, -1, 0]) - np.log(allx.min())) / (np.log(allx.max()) - np.log(allx.min())) if logx else (W[:, -1, 0] - allx.min()) / (allx.max() - allx.min()))))}",
             "fleet mean at each of the known positions (input, outcome): " + "; ".join(f"({g(W[:, j, 0].mean())}, {g(W[:, j, 1].mean())})" for j in range(N)),
             f"spread of the outcome across subjects at the first known position (standard deviation): {g(W[:, 0, 1].std())}; at the last: {g(W[:, -1, 1].std())}",
             f"{len(show)} subjects' known observations (input, outcome):"]
    lines += ["   " + "; ".join(f"({g(x)}, {g(y)})" for x, y in W[i]) for i in show]
    key = f"{int(c['order']):03d}"; open(os.path.join(out, key + ".txt"), "w").write("\n".join(lines) + "\n"); index.append({"key": key, "dataset": c["package"] + "/" + c["item"], "x": c["x"], "y": c["y"], "id": c["id"], "N": N, "subjects": len(keep), "logx": logx})
json.dump(index, open(os.path.join(out, "index.json"), "w"), indent=1); print(len(index), "window files")
