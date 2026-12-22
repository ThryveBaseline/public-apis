"""ARC-11 evidence weighting with memory across episodes (numpy reference; ../ctrl/controller.py is the same rule,
one call at a time).

A stream of N episodes of T positions. C configurations each give ll[c, i, t], the log-probability of the true state
at position t of episode i. obs[i, t] says whether that state is revealed (by the token at t + 1). state[i, t] is
what the tool announces at t. struct[i, t] marks an announced structural change at t.

An episode is cut into segments: one starts at position 0 and one at every announced structural change. Inside a
segment the weight on configuration c at position t is proportional to
    prior(s)[c] * exp(sum of ll[c, i, r] over revealed r in the segment with r < t),
where s is the state announced at the segment's first position. This is ARC-10's reset rule with a prior.

Priors:
  "equal"   1 / C. Exactly ARC-10's reset rule.
  "memory"  prior(s)[c] = (n[s][c] + alpha) / (sum_c n[s][c] + C * alpha). After each episode, every segment with at
            least one revealed position adds its closing posterior to n[s]: the normalised exp of the segment's own
            revealed evidence, from an equal start. Memory is cleared before the stream indices in mem_restart_at.

Loss bound: on the revealed positions of one segment, the mixture's loss exceeds configuration c's by at most
ln(1 / prior(s)[c])."""
import numpy as np


def _lse(a, axis=0):
    m = a.max(axis, keepdims=True)
    return (m + np.log(np.exp(a - m).sum(axis, keepdims=True))).squeeze(axis)


def run(ll, obs, state, struct, order, prior="memory", alpha=1.0, nstates=None, mem_restart_at=()):
    """Returns lp (N, T): the log-probability the mixture gave each true state; w (C, N, T): the weights; n: the
    final memory table (nstates, C); used (N, T, C): the prior in force at each position."""
    C, N, T = ll.shape
    S = int(state.max()) + 1 if nstates is None else nstates
    n = np.zeros((S, C)); lp = np.zeros((N, T)); w = np.zeros((C, N, T)); used = np.zeros((N, T, C)); ar = np.arange(T)
    clear = set(int(v) for v in mem_restart_at)
    for j, i in enumerate(order):
        if j in clear:
            n[:] = 0.0
        s = state[i]; e = np.where(obs[i][None], ll[:, i], 0.0)
        cum = np.cumsum(e, 1) - e
        last = np.maximum.accumulate(np.where(struct[i], ar, 0))
        within = cum - cum[:, last]
        pr = np.full((S, C), 1.0 / C) if prior == "equal" else (n + alpha) / (n.sum(1, keepdims=True) + C * alpha)
        used[i] = pr[s[last]]
        lw = np.log(used[i]).T + within
        lw = lw - _lse(lw, 0)[None]
        lp[i] = _lse(lw + ll[:, i], 0); w[:, i] = np.exp(lw)
        starts = np.unique(last); ends = np.concatenate([starts[1:], [T]])
        for a, b in zip(starts, ends):
            if obs[i, a:b].any():
                tot = e[:, a:b].sum(1); q = np.exp(tot - tot.max()); n[s[a]] += q / q.sum()
    return lp, w, n, used


def hedge(lps, obs, order, start=0):
    """Bayesian mixture of whole systems across the stream: lps (K, N, T) are the log-probabilities K systems gave
    the true states. From stream index `start` on, system k's weight is proportional to the product of what it gave
    the states revealed since then (earlier episodes, and earlier positions of this one). Before `start` it is
    system 0. Returns lp (N, T) and the weight on system 0 at each position (N, T)."""
    K, N, T = lps.shape
    acc = np.zeros(K); lp = np.zeros((N, T)); m0 = np.zeros((N, T))
    for j, i in enumerate(order):
        if j < start:
            lp[i] = lps[0, i]; m0[i] = 1.0; continue
        e = np.where(obs[i][None], lps[:, i], 0.0)
        lw = acc[:, None] + np.cumsum(e, 1) - e
        lw = lw - _lse(lw, 0)[None]
        lp[i] = _lse(lw + lps[:, i], 0); m0[i] = np.exp(lw[0])
        acc = acc + e.sum(1)
    return lp, m0
