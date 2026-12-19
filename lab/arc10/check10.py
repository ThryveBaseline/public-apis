"""ARC-10 deterministic checks of weigh10.py on synthetic predictors (no model). python3 -s check10.py <out.json>
1. reset() with no event equals full(); spec() with no event equals full(); spec() equals full() before the
   first event.
2. At an event position, reset() gives every predictor the same weight.
3. Weights lie in [0, 1] and sum to 1.
4. Causality: changing the states from position t on does not change any weight at positions <= t (beyond
   floating-point rounding, 1e-12: the exclusive running sum is computed as an inclusive one minus the term).
5. Loss bounds on revealed states, per sequence (exact Bayesian mixtures):
   full: loss <= min over predictors + ln 2.
   reset: on each segment between restarts, loss <= min over predictors on that segment + ln 2.
   spec: loss <= other's loss + ln 3; before the first event, loss <= tool's loss + ln 3; from it on,
   loss <= tool's loss + ln 3.
6. last_event, first_true and increments on hand-made examples."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import weigh10 as W  # noqa: E402

rng = np.random.default_rng(20261219)
B, T, K = 400, 24, 7


def fake():
    ps = [rng.dirichlet(np.ones(K) * a, size=(B, T)) for a in (0.3, 2.0)]
    xs = rng.integers(0, K, (B, T)); obs = rng.random((B, T)) < 0.35
    return ps, {"xs": xs, "obs": obs, "orc": np.full((B, T, K), 1.0 / K)}


def loss(q, ds, m):
    return np.where(ds["obs"] & m, W.nll(q, ds["xs"]), 0.0).sum(-1)


out = {}
ps, ds = fake()
none = np.zeros((B, T), bool)
ev = np.zeros((B, T), bool); pos = rng.integers(1, T, B); ev[np.arange(B), pos] = rng.random(B) < 0.7
f, r0, s0 = W.full(ps, ds), W.reset(ps, ds, none), W.spec(ps, ds, none)
out["1_reset_noevent_eq_full"] = float(np.abs(f - r0).max())
out["1_spec_noevent_eq_full"] = float(np.abs(f - s0).max())
s1 = W.spec(ps, ds, ev); before = np.arange(T)[None, :] < np.where(ev.any(1), ev.argmax(1), T)[:, None]
out["1_spec_before_event_eq_full"] = float(np.abs(np.where(before[None], f - s1, 0)).max())
r1 = W.reset(ps, ds, ev)
out["2_reset_equal_at_event"] = float(np.abs(r1[0][ev] - 0.5).max())
for n, w in (("full", f), ("reset", r1), ("spec", s1)):
    out[f"3_{n}_range_sum"] = [float(w.min()), float(w.max()), float(np.abs(w.sum(0) - 1).max())]
ds2 = dict(ds); xs2 = ds["xs"].copy(); t0 = 10; xs2[:, t0:] = rng.integers(0, K, (B, T - t0)); ds2["xs"] = xs2
for n, fn in (("full", lambda d: W.full(ps, d)), ("reset", lambda d: W.reset(ps, d, ev)), ("spec", lambda d: W.spec(ps, d, ev))):
    out[f"4_{n}_causal"] = float(np.abs(fn(ds)[:, :, :t0 + 1] - fn(ds2)[:, :, :t0 + 1]).max())
allm = np.ones((B, T), bool)
qf = W.mix(ps, f); lm = np.minimum(loss(ps[0], ds, allm), loss(ps[1], ds, allm))
out["5_full_bound_slack_min"] = float((lm + np.log(2) - loss(qf, ds, allm)).min())
qr = W.mix(ps, r1); seg = W.last_event(ev); worst = np.inf
for b in range(B):
    for st in np.unique(seg[b]):
        m = np.zeros((B, T), bool); m[b] = seg[b] == st
        lmin = min(loss(ps[0], ds, m)[b], loss(ps[1], ds, m)[b])
        worst = min(worst, lmin + np.log(2) - loss(qr, ds, m)[b])
out["5_reset_segment_bound_slack_min"] = float(worst)
qs = W.mix(ps, s1)
out["5_spec_other_bound_slack_min"] = float((loss(ps[1], ds, allm) + np.log(3) - loss(qs, ds, allm)).min())
out["5_spec_tool_before_slack_min"] = float((loss(ps[0], ds, before) + np.log(3) - loss(qs, ds, before)).min())
out["5_spec_tool_after_slack_min"] = float((loss(ps[0], ds, ~before) + np.log(3) - loss(qs, ds, ~before)).min())
e = np.array([[False, True, False, False, True, False]])
out["6_last_event"] = W.last_event(e).tolist()
out["6_first_true"] = W.first_true(np.array([[False, False, True, True, True]])).tolist()
out["6_increments"] = W.increments(np.array([[0, 0, 1, 1, 2, 2]])).tolist()
ok = (out["1_reset_noevent_eq_full"] < 1e-12 and out["1_spec_noevent_eq_full"] < 1e-12
      and out["1_spec_before_event_eq_full"] < 1e-12 and out["2_reset_equal_at_event"] < 1e-12
      and all(v[0] >= 0 and v[1] <= 1 and v[2] < 1e-12 for k, v in out.items() if k.startswith("3_"))
      and all(out[f"4_{n}_causal"] < 1e-12 for n in ("full", "reset", "spec"))
      and min(v for k, v in out.items() if k.startswith("5_")) > -1e-9
      and out["6_last_event"] == [[0, 1, 1, 1, 4, 4]] and out["6_first_true"] == [[False, False, True, False, False]]
      and out["6_increments"] == [[False, False, True, False, True, False]])
out["all_pass"] = bool(ok)
json.dump(out, open(sys.argv[1], "w"), indent=1)
print(json.dumps(out))
