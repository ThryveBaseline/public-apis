"""ARC-11 predictions. python3 -s build11.py <ID seed> <NOVEL> <OUT> <TRI> <FAR> <scratch> <out.npz>

Generates the five sets with ARC-10's generator, and saves per set: what the growing tool announces at each
position, the masks, the exact oracle's loss and correctness, the tool's own predictive, and the predictive of each
reused model (LX0, LXS, P64, TX, P256; seeds 0-2). No training. <scratch> holds the models of ARC-04 to ARC-08, whose
hashes are in ../arc10/MODELS.sha256."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "arc10"))
import eval10 as E   # noqa: E402
import weigh10 as W  # noqa: E402

tasks6, tasks8 = E.tasks6, E.tasks8
M = 7
MEMBERS = ("LX0", "LXS", "P64", "TX", "P256")


def lazy_states(tok):
    """What the growing tool can announce at t (from tokens up to t): 0-3 = number of grammar families
    contradicted so far (at least one still alive); 4 = grown; 5 = grown, and the grown family contradicted too."""
    u, prev_o = tok // (M + 1), tok % (M + 1)
    al = np.stack([tasks8._filter(tasks8._rows(n), u, prev_o, restart=False)[2] for n in tasks6.GRAMMAR], -1)
    alive = al.sum(-1); grown = alive == 0; g = grown.any(1)
    aff = np.ones_like(grown)
    if g.any():
        aff[g] = tasks8._filter(tasks8._rows("AFF"), u[g], prev_o[g], restart=False)[2]
    return np.where(~grown, 4 - alive, np.where(aff, 4, 5)).astype(np.int8), grown


if __name__ == "__main__":
    seeds = dict(zip(("ID", "NOVEL", "OUT", "TRI", "FAR"), map(int, sys.argv[1:6]))); SCR, OUT = sys.argv[6], sys.argv[7]
    sets = E.make_sets(seeds); out = {}
    for sn, ds in sets.items():
        st, grown = lazy_states(ds["tok"]); assert (grown == ds["grown"]).all()
        out[f"{sn}/state"] = st; out[f"{sn}/obs"] = ds["obs"]; out[f"{sn}/kind"] = ds["kind"]; out[f"{sn}/bad"] = ds["bad"]
        out[f"{sn}/grown"] = ds["grown"]; out[f"{sn}/nll_orc"] = W.nll(ds["orc"], ds["xs"])
        out[f"{sn}/trig"] = ds["trig"]; out[f"{sn}/repair"] = ds["repair"]
        out[f"{sn}/ok_orc"] = ds["orc"].argmax(-1) == ds["xs"]
        out[f"{sn}/xs"] = ds["xs"].astype(np.int8); out[f"{sn}/tok"] = ds["tok"].astype(np.int16)
        tok = ds["tok"]; info = {"u": tok // (M + 1), "prev_o": tok % (M + 1)}
        out[f"{sn}/p_TOOL"] = tasks8.lazy_tool(info)[0].astype(np.float32)
    for k in range(3):
        loaded = {n: E.load(os.path.join(SCR, E.MEMBERS[n].format(k=k))) for n in MEMBERS}
        for sn, ds in sets.items():
            for n in MEMBERS:
                p, _ = E.predict(*loaded[n], ds)
                out[f"{sn}/p_{n}_s{k}"] = p.astype(np.float32)
        print("seed", k, flush=True)
    np.savez(OUT, **out)
