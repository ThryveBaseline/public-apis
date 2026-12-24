"""ARC-18, a diagnostic after the registered run (decides nothing): where the two recorded failures were raised.

  python3 -s -B diag_fail.py <results/multi of the registered run> <folder with the fetched files>

The registered run recorded a singular matrix for the learner (T18, with T18s and T18f) in one spread cell of one
dataset, and for the control (T18n, with T18fn) in one shared cell of another. The harness records the error's name
and not where it was raised. This builds each of those cells again with the frozen harness, calls the frozen form
again, and prints the trace of the error, with the fleet's size. It reads which cells failed from the registered
run's result files. A form that does not fail again is reported as such: the cause is then not shown."""
import hashlib
import json
import os
import sys
import traceback

sys.dont_write_bytecode = True
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..")); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(1, os.path.join(HERE, "..", "..", "arc17"))
import real18 as R  # noqa: E402

reg, data = sys.argv[1:3]
for c in json.load(open(os.path.join(reg, "pool.json")))["candidates"]:
    if c["status"] != "in":
        continue
    rec = json.load(open(os.path.join(reg, "real", c["result"]))); bad = [(x["mode"], x["seed"], f, r.get("error")) for x in rec["cells"] for f, r in x["forms"].items() if r.get("rmse") is None]
    if not bad:
        continue
    path = os.path.join(data, f"{c['package']}__{c['item']}.csv"); assert hashlib.sha256(open(path, "rb").read()).hexdigest() == c["sha256"], "not the file the registered run read"
    subj = R.load(path, c["id"], c["t"], c["inputs"], c["y"]); d = len(c["inputs"].split("+")); N, keep = R.plan(subj, d)
    for mode, seed in sorted({(m, s) for m, s, _, _ in bad}):
        Xtr, otr, ytr, Xte, ote, yte, ok = R.fleet(subj, keep, N, mode, np.random.default_rng([seed, mode == "spread"]))
        print(f"\n=== {c['package']}/{c['item']} {mode} {seed}: {len(keep)} subjects, windows of {N}, {d} inputs; recorded: " + "; ".join(f"{f} {e}" for m, s, f, e in bad if (m, s) == (mode, seed)))
        print("    distinct values of each input within a window, smallest and median over subjects: " + ", ".join(f"x{j + 1} {int(min(len(set(r)) for r in Xtr[..., j]))} and {int(np.median([len(set(r)) for r in Xtr[..., j]]))}" for j in range(d)))
        for f in [f for m, s, f, _ in bad if (m, s) == (mode, seed)]:
            if f in ("T18f", "T18fn"):
                print(f"--- {f}: the same fits as {f[:-2] + f[-1:] if f.endswith('fn') else f[:-1]}, another choice among them; not called again"); continue
            try:
                R.run(f, Xtr, otr, ytr, Xte, ote, seed, {}); print(f"--- {f}: did not fail again")
            except Exception:
                print(f"--- {f}: failed again\n" + traceback.format_exc().replace(ROOT + os.sep, "").replace(ROOT, "."))
