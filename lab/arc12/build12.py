"""ARC-12 predictions. No training: LX0 (ARC-08) and P64 (ARC-04) are reused, seeds 0-2.

python3 -s build12.py <seed ID> <NOVEL> <OUT> <FAR> <NEAR> <TWO> <BEYOND> <BLIND> <N> <scratch> <out.npz> [blind.py]

Sets (N sequences of 24 positions): ID, NOVEL, OUT as in ARC-10; FAR (ARC-08's far worlds); NEAR, TWO and BEYOND
(new worlds one library term away, two terms away, and outside the library); BLIND (worlds written by blind
authors, registered from blind.py; skipped when no file is given).

For each set: the exact oracle; ARC-08's LAZY tool; the ladder tool; the flat tool on the first NF sequences; and
for each seed the plain model (P), the tool model fed by LAZY as trained (G), fed by the ladder (G12), and fed by
the flat tool on those NF sequences (GF)."""
import importlib.util
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tool12 as T  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "arc10"))
import eval10 as E  # noqa: E402
from tool12 import tasks8, tasks5  # noqa: E402
import tasks4  # noqa: E402

M = 7
NF = 500
NEW = {"FAR": (0, 1, 8, 9), "NEAR": (0, 1, 10, 11, 14), "TWO": (0, 1, 12), "BEYOND": (0, 1, 13, 15)}


def record(pred, prev_o, flag):
    """What the network receives from a tool: ARC-08's record8, for any tool's predictive."""
    B, Tn = prev_o.shape
    ctx = np.zeros((B, Tn, 2), np.float32); seen = prev_o[:, 1:] < M; o = np.where(seen, prev_o[:, 1:], 0)
    p = np.take_along_axis(pred[:, :-1], o[..., None], -1)[..., 0]
    ctx[:, 1:, 0] = np.where(seen, -np.log(p + 1e-3) / tasks8.LOGK, 0.0); ctx[:, 1:, 1] = seen
    return tasks4.features(pred), ctx, flag


def make_sets(seeds, N, blind=None):
    raw = {}
    tok, xs, info = tasks4.mix3(N, 24, 0.35, np.random.default_rng(seeds["ID"])); raw["ID"] = (tok, xs, info, tasks4.oracle4(info))
    for sn, kinds in (("NOVEL", (0, 1, 3, 4)), ("OUT", (0, 1, 6, 7))):
        tok, xs, info = tasks5.mix5(N, 24, 0.35, np.random.default_rng(seeds[sn]), kinds); raw[sn] = (tok, xs, info, tasks5.oracle5(info, kinds))
    new = dict(NEW)
    if blind:
        new["BLIND"] = (0, 1) + tuple(blind)
    for sn, kinds in new.items():
        tok, xs, info = T.mix12(N, 24, 0.35, np.random.default_rng(seeds[sn]), kinds); raw[sn] = (tok, xs, info, T.oracle12(info, kinds))
    return raw


if __name__ == "__main__":
    names = ("ID", "NOVEL", "OUT", "FAR", "NEAR", "TWO", "BEYOND", "BLIND")
    seeds = dict(zip(names, map(int, sys.argv[1:9]))); N, SCR, OUT = int(sys.argv[9]), sys.argv[10], sys.argv[11]
    blind = None
    if len(sys.argv) > 12:
        spec = importlib.util.spec_from_file_location("blind", sys.argv[12]); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        blind = []
        for i, (name, fn) in enumerate(mod.WORLDS):
            T.register(20 + i, name, fn); blind.append(20 + i)
    raw = make_sets(seeds, N, blind); out = {}; sets = {}; meta = {"N": N, "NF": NF, "names": {str(k): v for k, v in T.NAMES.items()}, "sets": {}}
    for sn, (tok, xs, info, orc) in raw.items():
        u, po = info["u"], info["prev_o"]
        t0 = time.time(); L8 = tasks8.record8(info); tl = time.time() - t0                 # F, ctx, flag, bad, grown, cost
        pl = tasks8.lazy_tool(info)[0]
        t0 = time.time(); pt, rung, spent, cost = T.ladder(u, po); tt = time.time() - t0
        t0 = time.time(); pf, spf, costf = T.flat(u[:NF], po[:NF]); tf = time.time() - t0
        assert abs(record(pl, po, L8[2])[0] - L8[0]).max() == 0 and abs(record(pl, po, L8[2])[1] - L8[1]).max() == 0
        sets[sn] = {"tok": tok, "lazy": L8[:3], "ladder": record(pt, po, L8[2]), "flat": record(pf, po[:NF], L8[2][:NF])}
        kind = info.get("kind", np.zeros(N, int))
        for key, v in (("xs", xs.astype(np.int8)), ("tok", tok.astype(np.int16)), ("obs", info["obs"]), ("kind", kind), ("grown", L8[4]), ("rung", rung.astype(np.int8)),
                       ("spent", spent), ("spent_flat", spf), ("orc", orc.astype(np.float32)), ("p_LAZY", pl.astype(np.float32)),
                       ("p_TOOL", pt.astype(np.float32)), ("p_FLAT", pf.astype(np.float32))):
            out[f"{sn}/{key}"] = v
        meta["sets"][sn] = {"seconds": {"lazy_record": tl, "ladder": tt, "flat_first_NF": tf}, "ladder_cost": {str(k): v for k, v in cost.items()}, "flat_cost": costf}
        print(sn, f"lazy {tl:.1f} s ladder {tt:.1f} s flat({NF}) {tf:.1f} s", {k: v["sequences"] for k, v in cost.items()}, flush=True)
    for k in range(3):
        G = E.load(os.path.join(SCR, E.MEMBERS["LX0"].format(k=k))); Pm = E.load(os.path.join(SCR, E.MEMBERS["P64"].format(k=k)))
        for sn, ds in sets.items():
            out[f"{sn}/p_G_s{k}"] = E.predict(*G, {"tok": ds["tok"], "lazy": ds["lazy"]})[0].astype(np.float32)
            out[f"{sn}/p_G12_s{k}"] = E.predict(*G, {"tok": ds["tok"], "lazy": ds["ladder"]})[0].astype(np.float32)
            out[f"{sn}/p_GF_s{k}"] = E.predict(*G, {"tok": ds["tok"][:NF], "lazy": ds["flat"]})[0].astype(np.float32)
            out[f"{sn}/p_P_s{k}"] = E.predict(*Pm, {"tok": ds["tok"]})[0].astype(np.float32)
        print("seed", k, flush=True)
    out["meta"] = np.array(json.dumps(meta))
    np.savez(OUT, **out)
