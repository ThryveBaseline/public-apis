"""dev2024 panel files (2024 values, 2023 as prev): shape checks and witnesses."""
import csv, json, os, sys, math, collections
import numpy as np
D = sys.argv[1]; pool = json.load(open(os.path.join(D, "pool.json"))); print("season", pool["season"], "candidates", len(pool["candidates"]))
for c in pool["candidates"]:
    subj = collections.defaultdict(list)
    for r in csv.DictReader(open(os.path.join(D, "data", f"{c['package']}__{c['item']}.csv"), newline="")):
        subj[r["id"]].append((float(r["x"]), float(r["y"]), None if r["prev"] == "" else float(r["prev"])))
    n = len(subj); L = {len(v) for v in subj.values()}; nprev = sum(all(p is not None for _, _, p in v) for v in subj.values()); part = sum(any(p is not None for _, _, p in v) and not all(p is not None for _, _, p in v) for v in subj.values())
    const = sum(max(y for _, y, _ in v) == min(y for _, y, _ in v) for v in subj.values())
    # window mean of y and of prev (index: both 1; raw: equal)
    dm = max(abs(np.mean([y for _, y, _ in sorted(v)[:5]]) - np.mean([p for _, _, p in sorted(v)[:5]])) for v in subj.values() if all(p is not None for _, _, p in v)) if nprev else None
    wm = max(abs(np.mean([y for _, y, _ in sorted(v)[:5]]) - 1) for v in subj.values()) if c["unit"] == "index" else None
    ys = np.array([[y for _, y, _ in sorted(v)] for v in subj.values()]); win = ys[:, :5]; sd = win.std()
    # which subject dominates the squared error of NAIVE beyond the window
    e = ((ys[:, 5:] - ys[:, 4:5]) ** 2).sum(1); top = np.argsort(-e)[:2]; ids = list(subj)
    neg = int((ys < 0).sum()); zero = int((ys == 0).sum())
    print(f"{c['package']:<14} unit {c['unit']:<5} subj {n:>3} (pool {c['subjects']}, with_prev pool {c['with_prev']} file {nprev}, partial prev {part}) weeks/subj {sorted(L)} const {const} | max|mean5(y)-mean5(prev)| {dm if dm is None else f'{dm:.1e}'} | index mean5-1 {wm if wm is None else f'{wm:.1e}'} | y range [{ys.min():.4g}, {ys.max():.4g}] zeros {zero} neg {neg} | window sd {sd:.4g} | NAIVE sq.err share of top subject {e[top[0]] / e.sum():.2f} ({ids[top[0]]}), second {e[top[1]] / e.sum():.2f}")
