"""ARC-10 weighting rules. Every rule mixes predictors ps (C, B, T, 7) with weights w (C, B, T). A weight at t uses
only the states revealed by the tokens up to t: x_s with obs[s] and s < t.

  full(ps, ds)              Bayesian model averaging: equal prior, weight proportional to the product of the
                            predictor's probabilities of the states revealed so far (ARC-09's bma).
  reset(ps, ds, event)      the same, with the comparison restarted at every position where event is true: from
                            there on, only evidence from that position on counts, for every predictor.
  spec(ps, ds, event)       specialists (Freund, Schapire, Singer and Warmuth 1997), for ps = [tool, other]: the
                            tool before and after its first change are two experts, each asleep while the other
                            is awake, and an asleep expert is taken to predict the mixture. Prior 1/3 each.
  hindsight(ps, ds)         per sequence, the predictor with the lowest summed excess over the oracle. It uses
                            hidden states, so it is a reference, not a system."""
import numpy as np


def nll(p, xs):
    return -np.log(np.take_along_axis(p, xs[..., None], -1)[..., 0] + 1e-12)


def evidence(ps, ds):
    ll = -np.stack([nll(p, ds["xs"]) for p in ps])
    ev = np.where(ds["obs"][None], ll, 0.0)
    return np.cumsum(ev, -1) - ev                                     # (C, B, T): evidence before t


def normalise(lw):
    w = np.exp(lw - lw.max(0, keepdims=True))
    return w / w.sum(0, keepdims=True)


def mix(ps, w):
    return np.einsum("cbt,cbtk->btk", w, np.stack(ps))


def last_event(event):
    """(B, T): the last position s <= t with event[s], or 0."""
    T = event.shape[1]
    return np.maximum.accumulate(np.where(event, np.arange(T)[None, :], 0), axis=1)


def full(ps, ds):
    return normalise(evidence(ps, ds))


def reset(ps, ds, event):
    cum = evidence(ps, ds)
    last = last_event(event)
    return normalise(cum - np.take_along_axis(cum, np.broadcast_to(last[None], cum.shape), -1))


def spec(ps, ds, event):
    assert len(ps) == 2
    cum = evidence(ps, ds)
    C, B, T = cum.shape
    first = np.where(event.any(1), event.argmax(1), T)
    after = np.arange(T)[None, :] >= first[:, None]
    g = np.minimum(first, T - 1)
    cg = np.take_along_axis(cum, np.broadcast_to(g[None, :, None], (C, B, 1)), -1)
    post = np.logaddexp(cg[0], cg[1]) - np.log(2) + cum[0] - cg[0]
    return normalise(np.stack([np.where(after, post, cum[0]), cum[1]]))


def hindsight(ps, ds):
    tot = np.stack([(nll(p, ds["xs"]) - nll(ds["orc"], ds["xs"])).sum(-1) for p in ps])
    best = tot.argmin(0)
    w = np.zeros((len(ps),) + ds["xs"].shape)
    w[best, np.arange(len(best))] = 1.0
    return w, best


def first_true(mask):
    """Event at the first position where mask turns true (mask is monotone in t)."""
    prev = np.concatenate([np.zeros_like(mask[:, :1]), mask[:, :-1]], 1)
    return mask & ~prev


def increments(count):
    prev = np.concatenate([np.zeros_like(count[:, :1]), count[:, :-1]], 1)
    return count > prev
