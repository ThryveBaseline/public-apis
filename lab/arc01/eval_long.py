"""ARC-01 Addendum C: evaluate named models on the registered test sets with evalarc's own functions.
python3 -s eval_long.py <models dir> <out json> <model name> [<model name> ...]
Written before any Addendum C model was trained."""
import json
import sys

MD, OUT, NAMES = sys.argv[1], sys.argv[2], sys.argv[3:]
import os  # noqa: E402
sys.argv = [sys.argv[0], MD, os.path.dirname(os.path.abspath(OUT)), "none"]   # evalarc acts only on e1/e3/e45
import evalarc as E  # noqa: E402

res = {}
for st in ("ID", "LONG", "SPARSE"):
    ds = E.dataset(st)
    for n in NAMES:
        P, rec, meta = E.load(n)
        res.setdefault(n, {"steps": meta["steps"], "train_sec": meta["log"][-1]["sec"] if meta["log"] else None})[st] = E.metrics(E.probs(P, ds["tok"], rec), ds)[0]
    print(st, "done", flush=True)
json.dump(res, open(OUT, "w"), indent=1)
for n in NAMES:
    print(n, res[n]["steps"], res[n]["train_sec"], {st: round(res[n][st]["excess_nll"], 4) for st in ("ID", "LONG", "SPARSE")})
