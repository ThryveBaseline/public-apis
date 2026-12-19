"""ARC-09 checks, run before registration. python3 -s check9.py <scratch dir>   (prints JSON)
Model-free, or on models trained in earlier experiments. No supernet is trained or evaluated here.
  equivalence: each configuration of model9, given an earlier model's weights, reproduces that model's logits:
    plain <- ARC-04's P (model.forward); loop <- ARC-04's R (model4.forward); tool <- ARC-05's TX (model4b.forward,
    record width 2); both <- ARC-04's RT (model4.forward with the same tool features). The one-hot and unused rows of
    W_ctx are 0 here.
  evidence: on every set, obs[s] is exactly the event that the token at s + 1 shows x_s (bma()'s evidence is what the
    tokens up to t reveal, nothing more).
  bma: weights are uniform at t = 0 and sum to 1; per sequence, the mixture's summed log-loss on the revealed states
    is at most the best member's plus ln(C) (the standard bound), checked with ARC-04's P and ARC-05's TX.
  config draws: how often each configuration is drawn in 4000 steps for seeds 0-2.
  triggers: the share of sequences and positions at which the repairing tool has been contradicted at least once,
    on each of the five evaluation sets (a property of the sequences, the same for every system)."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import eval9 as E  # noqa: E402
import model9  # noqa: E402
from eval9 import tasks4, tasks5, tasks6, tasks8, tasks4b, model, model4b  # noqa: E402
import model4  # noqa: E402

SCR = sys.argv[1]
out = {}


def set_from(tok, xs, info, orc):
    _, _, _, bad = tasks4b.record(info); R2 = tasks6.record6(info, 2)
    return {"tok": tok, "xs": xs, "kind": info["kind"], "orc": orc, "bad": bad, "obs": info["obs"],
            "trig": tasks6.contra_count(R2[1]) >= 1, "rec": R2[:3], "info": info}


tok, xs, info = tasks5.mix5(300, 24, 0.35, np.random.default_rng(31), (0, 1, 2, 6))
ds = set_from(tok, xs, info, tasks5.oracle5(info, (0, 1, 2, 6)))
F, ctx, flag = ds["rec"]
D = 64


def npz(path):
    z = np.load(path); return [z[f"p{i}"] for i in range(len([f for f in z.files if f != "meta"]))]


def supernet(vals_base, alpha=None, beta=None, W_tool=None, W_ctx2=None):
    P = model.init_params(56, D, 4, 7, 0); base, extra = model9.make(D); bp = model.base_params(P)
    for p, v in zip(bp, vals_base):
        p.v = v
    if alpha is not None:
        extra[0].v = alpha; extra[1].v = beta
    if W_tool is not None:
        extra[2].v = W_tool
    W = np.zeros((2 + model9.NC, D), np.float32)
    if W_ctx2 is not None:
        W[:2] = W_ctx2
    extra[3].v = W
    return P, base


eq = {}
nb = len(model.base_params(model.init_params(56, D, 4, 7, 0)))
v = npz(f"{SCR}/arc04/models/P_s0.npz")
P, base = supernet(v[:nb])
Pp = model.init_params(56, D, 4, 7, 0)
for p, x in zip(model.base_params(Pp), v):
    p.v = x
eq["plain_vs_P"] = float(np.abs(model9.forward(P, tok, base, F, ctx, flag, 0).v - model.forward(Pp, tok, None).v).max())
v = npz(f"{SCR}/arc04/models/R_s0.npz")
P, base = supernet(v[:nb], alpha=v[nb], beta=v[nb + 1])
Pr = model.init_params(56, D, 4, 7, 0); cr, er = model4.make_cfg("R", D)
for p, x in zip(model.base_params(Pr) + er, v):
    p.v = x
eq["loop_vs_R"] = float(np.abs(model9.forward(P, tok, base, F, ctx, flag, 1).v - model4.forward(Pr, tok, cr)[0].v).max())
v = npz(f"{SCR}/arc05/models/TX_s0.npz")
P, base = supernet(v[:nb], W_tool=v[nb], W_ctx2=v[nb + 1])
Pt = model.init_params(56, D, 4, 7, 0)
sys.path.insert(0, os.path.join(HERE, "..", "arc06"))
import model6  # noqa: E402
ct, et = model6.make_cfg(D, 2)
for p, x in zip(model.base_params(Pt) + et, v):
    p.v = x
eq["tool_vs_TX"] = float(np.abs(model9.forward(P, tok, base, F, ctx, flag, 2).v
                                - model4b.forward(Pt, tok, ct, F, ctx, flag)[0].v).max())
v = npz(f"{SCR}/arc04/models/RT_s0.npz")
P, base = supernet(v[:nb], alpha=v[nb], beta=v[nb + 1], W_tool=v[nb + 2])
Prt = model.init_params(56, D, 4, 7, 0); crt, ert = model4.make_cfg("RT", D)
for p, x in zip(model.base_params(Prt) + ert, v):
    p.v = x
eq["both_vs_RT"] = float(np.abs(model9.forward(P, tok, base, F, ctx, flag, 3).v
                                - model4.forward(Prt, tok, crt, F)[0].v).max())
out["equivalence_max_abs_logit_diff"] = eq

ev = {}
sets = {}
tok, xs, info = tasks4.mix3(300, 24, 0.35, np.random.default_rng(32)); sets["ID"] = (tok, xs, info, tasks4.oracle4(info))
for sn, seed, kinds in (("NOVEL", 33, (0, 1, 3, 4)), ("OUT", 34, (0, 1, 6, 7)), ("TRI", 35, (0, 1, 5))):
    tok, xs, info = tasks5.mix5(300, 24, 0.35, np.random.default_rng(seed), kinds); sets[sn] = (tok, xs, info, tasks5.oracle5(info, kinds))
tok, xs, info = tasks8.mix8(300, 24, 0.35, np.random.default_rng(36), (0, 1, 8, 9)); sets["FAR"] = (tok, xs, info, tasks8.oracle8(info, (0, 1, 8, 9)))
for sn, (tok, xs, info, orc) in sets.items():
    po = info["prev_o"]; ob = info["obs"]
    ev[sn] = bool(((po[:, 1:] < 7) == ob[:, :-1]).all() and (np.where(ob[:, :-1], xs[:, :-1], 7) == po[:, 1:]).all()
                  and (po[:, 0] == 7).all())
out["evidence_semantics_ok"] = ev

d2 = set_from(*sets["OUT"])
mt = E.load(f"{SCR}/arc05/models/TX_s0.npz"); mp = E.load(f"{SCR}/arc04/models/P_s0.npz")
ptx, _ = E.predict(mt[0], mt[1], mt[2], d2); pp, _ = E.predict(mp[0], mp[1], mp[2], d2)
q, w = E.bma([pp, ptx], d2)
lq = np.where(d2["obs"], E.nll(q, d2["xs"]), 0).sum(-1)
lm = np.minimum(np.where(d2["obs"], E.nll(pp, d2["xs"]), 0).sum(-1), np.where(d2["obs"], E.nll(ptx, d2["xs"]), 0).sum(-1))
out["bma"] = {"uniform_at_t0": bool(np.allclose(w[:, :, 0], 0.5)), "weights_sum_to_1": bool(np.allclose(w.sum(0), 1)),
              "max_regret_minus_ln2": float((lq - lm - np.log(2)).max()),
              "bound_holds_every_sequence": bool((lq <= lm + np.log(2) + 1e-9).all())}

out["config_draws_4000"] = {s: np.bincount(np.random.default_rng(50_000 + s).integers(model9.NC, size=4000),
                                           minlength=model9.NC).tolist() for s in (0, 1, 2)}

test = E.make_sets()
out["triggers_on_test_sets"] = {sn: {"share_seq": round(float(t["trig"].any(1).mean()), 4),
                                     "share_pos": round(float(t["trig"].mean()), 4),
                                     "share_seq_by_kind": {E.NAMES[int(k)]: round(float(t["trig"][t["kind"] == k].any(1).mean()), 4)
                                                           for k in np.unique(t["kind"])}}
                                for sn, t in test.items()}
print(json.dumps(out, indent=1))
