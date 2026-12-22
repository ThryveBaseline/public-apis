"""ARC-12: which worlds lie within the ladder's reach? python3 -s reach12.py <out.json> [blind.py]

A world instance is a rule with its constants (a, c) fixed. Its rung is the lowest rung holding a law equal to
the rule on every (x, y, u), or "beyond" when no rung up to the top holds one. This is computed from the rule
and the library alone, with no data."""
import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tool12 as T  # noqa: E402

M = 7


def law_tables():
    """For each rung, the set of next-x tables (over u, x, y) of its laws."""
    X, Y = np.divmod(np.arange(M * M), M); out = []
    for r in range(T.TOP + 1):
        NS, S, _ = T.tables(T.rung_laws(r))
        nx = (NS // M) if S > M else NS[:, :, X]                          # (7, H, 49)
        out.append({nx[:, h, :].astype(np.int8).tobytes() for h in range(nx.shape[1])})
    return out


def rung_of(fn, a, c, tabs):
    X, Y = np.divmod(np.arange(M * M), M)
    tgt = np.stack([np.asarray(fn(X, Y, np.full(M * M, v), a, c)) % M for v in range(M)]).astype(np.int8).tobytes()
    for r, s in enumerate(tabs):
        if tgt in s:
            return r
    return None


if __name__ == "__main__":
    if len(sys.argv) > 2:
        spec = importlib.util.spec_from_file_location("blind", sys.argv[2]); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        for i, (name, fn) in enumerate(mod.WORLDS):
            T.register(20 + i, name, fn)
    tabs = law_tables(); res = {}
    for k, (name, fn) in sorted(T.RULES.items()):
        rs = [rung_of(fn, a, c, tabs) for a in range(1, M) for c in range(1, M)]
        cnt = {str(r): rs.count(r) for r in (0, 1, 2, 3)}; cnt["beyond"] = rs.count(None)
        res[name] = {"kind": k, "instances_by_rung": cnt,
                     "class": "beyond" if cnt["beyond"] == 36 else ("within" if cnt["beyond"] == 0 else "partly")}
        print(f"{name:<14} kind {k:>2}  instances by rung {cnt}  {res[name]['class']}")
    json.dump(res, open(sys.argv[1], "w"), indent=1)
