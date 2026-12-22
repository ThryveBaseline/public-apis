"""ARC-13: a ladder that keeps what it learns across problems, by three mechanisms.

ARC-12's ladder starts every sequence from the same grammar. Here the tool reads a stream of sequences in order
and keeps something from each. What it publishes for a sequence depends on earlier sequences and on this
sequence's tokens up to the current position, and on nothing else.

Memory. At the end of a sequence (never before), if the tool is not spent, each law of the rung that was
publishing receives the posterior mass it holds. For the next sequence, rung 0 is
  - the grammar, with weights alpha * (ARC-08's prior) + the grammar laws' counts, and
  - every other law whose count has reached `need`, with weight equal to its count.
The rest of the ladder is unchanged: when rung 0 is contradicted the tool climbs as before.

Abstraction. A template fixes some coefficients of a law and leaves one or two free. Candidate templates come from
counted laws. Taking the densest first (count per law), a template is adopted when, among its laws not already
taken and not in the grammar, at least `strong` have a count of at least `need` and at least
max(3, share * their number) have a count of at least `seen`; all of those laws then join rung 0 and share the
template's count equally. This lets the tool expect members of a family it has not yet met.

Tabulation (tab13.py holds the tables). A sequence that ends on the top rung has exhausted every cheaper
explanation the language offers; its fully observed transitions are filed in a table with other sequences that
agree with it. A table with at least `t_seq` sequences and `t_cells` known cells, and not within `t_near` of a
first-order law of the language, is consulted: it predicts alongside the ladder, and the two are weighed by the
probability each gave the states revealed so far in the sequence. A sequence that ends with one table holding
more than half of the weight is filed in that table and credits no law.

With learning off this is ARC-12's ladder exactly."""
import itertools
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("ARC13_ARC12") or os.path.join(HERE, "..", "arc12"))
import tool12 as T  # noqa: E402
import tab13  # noqa: E402

M = 7


def filt1(tab, pr, u, po, restart=False, split=None):
    """One sequence. Returns the predictive (T,7); alive (T); the surviving (law, weight) at the end, or None if
    every law was contradicted; the trajectory-steps followed; and, when split is given, the share of the
    posterior on laws numbered split or higher at each position."""
    NS, S, xs_ = tab; H = NS.shape[1]; second = S > M; Tn = len(u)
    law = np.repeat(np.arange(H, dtype=np.int32), S); wt = np.repeat(pr, S) / S; st = None
    out = np.zeros((Tn, M)); AL = np.zeros(Tn, bool); share = np.zeros(Tn); alive = True; full = True; steps = 0
    for t in range(Tn):
        o = po[t]
        if o < M and st is not None:
            keep = xs_[st] == o
            if keep.any():
                law, st, wt = law[keep], st[keep], wt[keep]; full = False
            else:
                alive = False
                if not restart:
                    return out, AL, None, steps, share
                s_ok = np.where(xs_ == o)[0].astype(np.int16)
                law = np.repeat(np.arange(H, dtype=np.int32), len(s_ok)); st = np.tile(s_ok, H); wt = np.repeat(pr, len(s_ok)); full = False
        v = u[t]
        st = NS[v].ravel() if st is None else (np.take_along_axis(NS[v], st.reshape(H, S), 1).ravel() if full else NS[v][law, st])
        steps += len(st)
        h = np.bincount((st // M) if second else st, weights=wt, minlength=M); tot = h.sum()
        out[t] = h / tot; AL[t] = alive
        if split is not None:
            share[t] = wt[law >= split].sum() / tot
    return out, AL, (law, wt), steps, share


def dom(slot):
    """Values a free coefficient ranges over: the constant may be 0; a1, m and term coefficients are 1..6."""
    return range(0, M) if slot == 2 else range(1, M)


class Ladder13:
    def __init__(self, learn=True, abstract=True, tabulate=False, top=T.TOP, lib=T.LIB, need=1.5, alpha=1.0, floor=0.05, seen=0.5, share=0.25,
                 t_seq=6, t_cells=14, t_max=40, t_leak=0.02, t_near=0.1, strong=3):
        self.learn, self.abstract, self.tabulate, self.top, self.lib = learn, abstract, tabulate, top, lib
        self.t_seq, self.t_cells, self.t_max, self.t_leak, self.t_near = t_seq, t_cells, t_max, t_leak, t_near
        self.strong = strong
        self.need, self.alpha, self.floor, self.seen, self.share = need, alpha, floor, seen, share
        self.L = [T.rung_laws(r, lib) for r in range(top + 1)]
        self.tab = [None] + [T.tables(self.L[r], lib) for r in range(1, top + 1)]
        self.pr = [T.rung_prior(r, lib) for r in range(top + 1)]
        self.cg = np.zeros(len(self.L[0])); self.counts = {}; self.mem = []; self.templates = []
        self.gram = {tuple(int(v) for v in r) for r in self.L[0]}
        self.L0 = self.L[0]; self.tab0 = T.tables(self.L0, lib); self.pr0 = self.pr[0]
        self.TB = tab13.Tables() if tabulate else None; self.nseen = 0; self.ex_ids = []; self.ex_P = None; self.ex_w = None
        if tabulate:                                        # every first-order law the language holds, as a table
            fo = []
            for r in range(top + 1):
                L = self.L[r]; own = np.ones(len(L), bool)
                for i, n in enumerate(lib):
                    if T.TERMS[n][0]:
                        own &= L[:, 3 + i] == 0
                if own.any():
                    NS, S, _ = T.tables(L[own], lib); fo.append(NS.transpose(1, 2, 0).reshape(int(own.sum()), M * M))
            self.FO = np.concatenate(fo).astype(np.int8)

    def _members(self):
        """Weights of the laws of rung 0 that are not in the grammar."""
        w = {}; self.templates = []
        if self.abstract:
            cand = {}
            for k, n in self.counts.items():
                if n < self.seen:
                    continue
                slots = [s for s in range(len(k)) if (s == 2 or k[s] != 0)]
                for r in (1, 2):
                    for free in itertools.combinations(slots, r):
                        cand.setdefault((tuple(None if i in free else v for i, v in enumerate(k)), free), set()).add(k)
            order = []
            for (pat, free), got in cand.items():
                if len(got) < 3:
                    continue
                rows = []
                for vals in itertools.product(*[dom(s) for s in free]):
                    k = list(pat)
                    for s, v in zip(free, vals):
                        k[s] = v
                    rows.append(tuple(k))
                order.append((-sum(self.counts.get(k, 0.0) for k in rows) / len(rows), len(rows), str(pat), pat, free, rows))
            for _, _, _, pat, free, rows in sorted(order):
                res = [k for k in rows if k not in w and k not in self.gram]; got = [k for k in res if self.counts.get(k, 0.0) >= self.seen]
                held = sum(self.counts.get(k, 0.0) >= self.need for k in res)
                if held >= self.strong and len(got) >= max(3, self.share * len(res)):
                    tot = sum(self.counts.get(k, 0.0) for k in res); self.templates.append((pat, free, len(res), len(got), tot))
                    for k in res:
                        w[k] = tot / len(res)
        for k, n in self.counts.items():
            if k not in w and n >= self.need:
                w[k] = n
        return w

    def _build0(self):
        w = self._members(); rows = sorted(w)
        if rows != self.mem:
            self.mem = rows
            self.L0 = np.concatenate([self.L[0], np.array(rows, int).reshape(len(rows), self.L[0].shape[1])]); self.tab0 = T.tables(self.L0, self.lib)
        v = np.concatenate([self.alpha * self.pr[0] + self.cg, np.array([w[k] for k in rows], float)]); self.pr0 = v / v.sum()

    def _experts(self):
        """Tables large enough to be consulted, leaving out any the language already expresses."""
        TB = self.TB; self.ex_ids = []; self.ex_P = None; self.ex_w = None
        cand = [j for j in np.argsort(-TB.nseq[:TB.n])[:4 * self.t_max] if TB.nseq[j] >= self.t_seq and (TB.maj[j] >= 0).sum() >= self.t_cells]
        keep = []
        for j in cand:
            k = TB.maj[j] >= 0
            if (self.FO[:, k] != TB.maj[j][k][None]).sum(1).min() > self.t_near * k.sum():
                keep.append(j)
            if len(keep) == self.t_max:
                break
        if not keep:
            return
        P = np.full((len(keep), M, M, M), 1.0 / M)             # P[e, u, x, x']
        for e, j in enumerate(keep):
            mj = TB.maj[j].reshape(M, M)                       # [x, u]
            for x in range(M):
                for v in range(M):
                    if mj[x, v] >= 0:
                        P[e, v, x] = 0.0; P[e, v, x, mj[x, v]] = 1.0
        self.ex_P = (1 - self.t_leak) * P + self.t_leak / M
        self.ex_ids = [int(TB.ids[j]) for j in keep]; self.ex_w = TB.nseq[keep].astype(float)

    def _experts_run(self, u, po):
        """Each consulted table's prediction (E,T,7) and the probability it gave each revealed state (E,T)."""
        E = len(self.ex_ids); Tn = len(u); b = np.full((E, M), 1.0 / M); pe = np.zeros((E, Tn, M)); le = np.ones((E, Tn))
        for t in range(Tn):
            if po[t] < M:
                le[:, t] = b[:, po[t]]; b = np.zeros((E, M)); b[:, po[t]] = 1.0
            b = np.einsum("ex,exy->ey", b, self.ex_P[:, u[t]]); pe[:, t] = b
        return pe, le

    def run(self, u, po):
        if self.tabulate:
            return self._run_tab(u, po)
        return self._run(u, po) + (np.zeros(len(u), bool),)

    def _run_tab(self, u, po):
        """As _run, with the tables consulted alongside the ladder, position by position. Ladder and tables are
        weighed by the probability each gave the states revealed so far. The ladder climbs at a position only if
        the rung it publishes is contradicted there and the tables hold no more than half of the weight; a
        contradicted rung that has not been replaced counts as a uniform guess."""
        Tn = len(u); ng = len(self.cg); E = len(self.ex_ids); rev = po < M; uni = np.full(M, 1.0 / M)
        if E:
            pe, le = self._experts_run(u, po); prior = np.append(self.ex_w, max(self.nseen + 1.0 - self.ex_w.sum(), 0.05 * (self.nseen + 1.0)))
            logE = np.log(prior[:E] / prior.sum())[:, None] + np.cumsum(np.log(le), 1); logL = np.log(prior[E] / prior.sum())
        F = {0: filt1(self.tab0, self.pr0, u, po, split=ng)}; steps = F[0][3]; c = 0
        pred = np.zeros((Tn, M)); pub = np.zeros((Tn, M)); rung = np.zeros(Tn, int); spent = np.zeros(Tn, bool); tabled = np.zeros(Tn, bool); wtab = np.zeros((E, Tn))
        for t in range(Tn):
            wL = 1.0
            if E:
                if t and rev[t]:
                    logL += np.log(0.95 * pub[t - 1, po[t]] + 0.05 / M)
                lw = np.append(logE[:, t], logL); w = np.exp(lw - lw.max()); w /= w.sum(); wL = w[E]; wtab[:, t] = w[:E]; tabled[t] = w[:E].sum() > 0.5
            while c < self.top and not F[c][1][t] and not tabled[t]:
                c += 1; F[c] = filt1(self.tab[c], self.pr[c], u, po, restart=(c == self.top)); steps += F[c][3]
            dead = c < self.top and not F[c][1][t]
            pub[t] = uni if dead else F[c][0][t]; rung[t] = c; spent[t] = c == self.top and not F[c][1][t]
            pred[t] = pub[t] if not E else wL * pub[t] + wtab[:, t] @ pe[:, t]
        known = ~tabled & (rung == 0) & F[0][1] & (F[0][4] > 0.5)
        if self.learn:
            self.nseen += 1; cells = tab13.cells_of(u, po); who = int(wtab[:, -1].argmax()) if E and wtab[:, -1].max() > 0.5 else None
            if who is not None:
                if cells:
                    self.TB.add(cells, into=self.ex_ids[who])
            else:
                fin = F[c][2] if (c == self.top or F[c][1][-1]) else None
                self._learn(fin, c, self.L0 if c == 0 else self.L[c], spent, ng)
                if c == self.top and cells:
                    self.TB.add(cells)
            self._experts()
        return pred, rung, spent, known, steps, tabled

    def _learn(self, fin, r_end, L_end, spent, ng):
        if fin is not None and not spent.any():
            law, wt = fin; mass = np.bincount(law, weights=wt, minlength=len(L_end)); mass = mass / mass.sum()
            if r_end == 0:
                self.cg += mass[:ng]
                for j in np.where(mass[ng:] > 1e-9)[0]:
                    k = self.mem[j]; self.counts[k] = self.counts.get(k, 0.0) + mass[ng + j]
            else:
                for h in np.where(mass >= self.floor)[0]:
                    k = tuple(int(v) for v in L_end[h]); self.counts[k] = self.counts.get(k, 0.0) + mass[h]
            self._build0()

    def _run(self, u, po):
        """pred (T,7); rung (T); spent (T); known (T): rung 0 publishes and remembered laws hold more than half of
        its posterior; trajectory-steps followed."""
        Tn = len(u); ng = len(self.cg)
        pred, alive, fin, steps, share = filt1(self.tab0, self.pr0, u, po, split=ng)
        rung = np.zeros(Tn, int); spent = np.zeros(Tn, bool); need = ~alive; known = alive & (share > 0.5); r_end, L_end = 0, self.L0
        for r in range(1, self.top + 1):
            if not need.any():
                break
            p, al, f, s, _ = filt1(self.tab[r], self.pr[r], u, po, restart=(r == self.top)); steps += s
            pred = np.where(need[:, None], p, pred); rung = np.where(need, r, rung)
            nxt = need & ~al
            if r == self.top:
                spent = nxt
            if not nxt.any() or r == self.top:
                fin, r_end, L_end = f, r, self.L[r]
            need = nxt
        if self.learn:
            self._learn(fin, r_end, L_end, spent, ng)
        return pred, rung, spent, known, steps


def stream(tool, u, po):
    """Runs the tool over the sequences in order. Also returns, for each sequence, the number of laws rung 0 held
    beyond the grammar when the sequence began, and the trajectory-steps followed."""
    B, Tn = u.shape; pred = np.zeros((B, Tn, M)); rung = np.zeros((B, Tn), int); spent = np.zeros((B, Tn), bool); known = np.zeros((B, Tn), bool)
    nmem = np.zeros(B, int); steps = np.zeros(B); tabled = np.zeros((B, Tn), bool)
    for i in range(B):
        nmem[i] = len(tool.mem); pred[i], rung[i], spent[i], known[i], steps[i], tabled[i] = tool.run(u[i], po[i])
    return pred, rung, spent, known, nmem, steps, tabled


def random_laws(B, Tn, p_obs, rng, rung=2, lib=T.LIB):
    """Sequences that each follow a law drawn afresh from one rung (so laws almost never recur)."""
    tok, xs, info = T.tasks.haw(B, Tn, p_obs, rng, m=M); u, obs = info["u"], info["obs"]
    L = T.rung_laws(rung, lib); rows = L[rng.integers(0, len(L), B)]; x0 = rng.integers(0, M, B); y0 = rng.integers(0, M, B)
    for i in range(B):
        x, y = int(x0[i]), int(y0[i]); r = rows[i]
        for t in range(Tn):
            v = int(u[i, t]); nx = r[0] * x + r[1] * v + r[2] + sum(int(r[3 + j]) * int(T.TERMS[n][1](x, y, v)) for j, n in enumerate(lib))
            x, y = int(nx) % M, x; xs[i, t] = x
    prev_o = np.full((B, Tn), M); prev_o[:, 1:] = np.where(obs[:, :-1], xs[:, :-1], M)
    info.update(u=u, prev_o=prev_o, kind=np.full(B, 99), rows=rows)
    return u * (M + 1) + prev_o, xs, info
