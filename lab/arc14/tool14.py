"""ARC-14: a ladder that invents terms for its own language while it reads a stream.

ARC-13's tool keeps laws, abstracts over them and tabulates single laws, but every law it can write uses the four
terms it was given. Here the tool adds terms. A sequence that ends on the top rung with no table in charge is kept
as unsolved. Every `period` sequences, if at least `fresh` unsolved sequences have arrived since the last search,
the tool scores every candidate term (enum14) by the evidence the unsolved sequences give for it (evid14), and
adopts the best while it stands above the threshold  log(candidates * sleeps / alpha),  removing the sequences
each adopted term explains before scoring the rest again. At most `sleeps` searches are made.

A law with an invented term h is  x' = a1 x + m u + c + b h(x, y, u)  with a1, m, c in 0..6 and b in 1..6: 2,058
laws for each term. They form a rung of their own, between the laws with one original term and the laws with two.
Memory, abstraction and tables work on them as on any other law. Until a term is adopted this is ARC-13's tool
exactly.

With `refile`, the tables are rebuilt whenever the language grows: the tool keeps the sequences it filed, drops
those that a law with a newly adopted term explains (on five or more later revealed states), and files the rest
again in their order."""
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("ARC14_ARC13") or os.path.join(HERE, "..", "arc13"))
import tool13 as T13  # noqa: E402
from tool13 import T  # noqa: E402
import tab13  # noqa: E402
import enum14  # noqa: E402
import evid14  # noqa: E402

M = 7


class Ladder14(T13.Ladder13):
    def __init__(self, cands=None, period=300, fresh=100, alpha=0.01, sleeps=16, max_terms=16, per_sleep=4, buffer=1500, shortlist=200, screen_n=150,
                 workers=1, refile=False, **kw):
        kw.setdefault("tabulate", True); T13.Ladder13.__init__(self, **kw)
        self.base_lib, self.base, self.base_top = self.lib, list(self.L), self.top; self.new = []
        self.period, self.fresh, self.max_terms, self.per_sleep, self.buffer = period, fresh, max_terms, per_sleep, buffer
        self.shortlist, self.screen_n, self.workers, self.sleeps, self.refile = shortlist, screen_n, workers, sleeps, refile; self.filed = []
        self.res = []; self.n_run = 0; self.since = 0; self.search_steps = 0.0; self.search_sec = 0.0; self.journal = []
        if cands is not None:
            self.H, self.txt, self.size = cands; self.live = np.ones(len(self.H), bool); self.thr = float(np.log(len(self.H) * sleeps / alpha))
        else:
            self.H = None

    def grow(self, terms):
        """terms: (name, table[x, y, u]) pairs. Rebuilds the rungs; what the tool remembers is kept."""
        for name, tb in terms:
            tb = np.asarray(tb) % M; T.TERMS[name] = (bool((tb != tb[:, :1, :]).any()), (lambda x, y, u, tb=tb: tb[x, y, u])); self.new.append(name)
        self.lib = self.base_lib + tuple(self.new); n = 3 + len(self.lib)
        pad = [np.concatenate([b, np.zeros((len(b), n - b.shape[1]), int)], 1) for b in self.base]
        rows = np.array([(a, m, c) for a in range(M) for m in range(M) for c in range(M)]); inv = []
        for j in range(len(self.new)):
            for b in range(1, M):
                R = np.zeros((len(rows), n), int); R[:, :3] = rows; R[:, 3 + len(self.base_lib) + j] = b; inv.append(R)
        self.L = pad[:self.base_top] + [np.concatenate(inv)] + pad[self.base_top:]; self.top = self.base_top + 1
        self.tab = [None] + [T.tables(self.L[r], self.lib) for r in range(1, self.top + 1)]
        self.pr = [T.rung_prior(0, self.base_lib)] + [np.full(len(self.L[r]), 1.0 / len(self.L[r])) for r in range(1, self.top + 1)]
        self.counts = {tuple(k) + (0,) * (n - len(k)): v for k, v in self.counts.items()}
        self.gram = {tuple(int(v) for v in r) for r in self.L[0]}; self.mem = None; self._build0()
        if self.tabulate:
            fo = []
            for r in range(self.top + 1):
                Lr = self.L[r]; own = np.ones(len(Lr), bool)
                for i, nm in enumerate(self.lib):
                    if T.TERMS[nm][0]:
                        own &= Lr[:, 3 + i] == 0
                if own.any():
                    NS, S, _ = T.tables(Lr[own], self.lib); fo.append(NS.transpose(1, 2, 0).reshape(int(own.sum()), M * M))
            self.FO = np.concatenate(fo).astype(np.int8); self._experts()

    def run(self, u, po):
        filed = int(self.TB.nseq[:self.TB.n].sum()) if self.refile and self.tabulate else 0
        out = T13.Ladder13.run(self, u, po); self.n_run += 1
        if self.refile and self.tabulate and int(self.TB.nseq[:self.TB.n].sum()) > filed:
            self.filed.append((u.copy(), po.copy()))
        if self.H is not None:
            if out[1][-1] == self.top and not out[5][-1]:
                self.res.append((u.copy(), po.copy())); self.since += 1
            if self.n_run % self.period == 0 and self.since >= self.fresh and len(self.new) < self.max_terms and len(self.journal) < self.sleeps:
                self.sleep()
        return out

    def sleep(self):
        t0 = time.time(); res = self.res[-self.buffer:]; self.since = 0
        u = np.array([r[0] for r in res]); po = np.array([r[1] for r in res]); D = evid14.prep(u, po)
        note = {"at": self.n_run, "unsolved": len(res), "usable": int(len(D["idx"])), "adopted": []}
        if len(D["idx"]) >= 20:
            ids = np.where(self.live)[0]
            top, ev, NS, steps, _ = evid14.search(self.H[ids], D, shortlist=self.shortlist, screen_n=self.screen_n, rng=np.random.default_rng(self.n_run), workers=self.workers)
            self.search_steps += steps; use = np.ones(len(D["idx"]), bool); got = []; note["best"] = round(float(ev.max()), 1)
            while len(got) < self.per_sleep and len(self.new) + len(got) < self.max_terms:
                evs = np.array([evid14.log_e(NS[i], D["Q"], use) for i in range(len(top))]); evs[[g[0] for g in got]] = -np.inf
                i = int(np.lexsort((self.size[ids[top]], -np.round(evs, 6)))[0])
                if evs[i] < self.thr:
                    break
                got.append((i, float(evs[i]), int((use & (NS[i] > 0)).sum()))); use &= NS[i] == 0
            if got:
                self.grow([("t:" + str(self.txt[ids[top[i]]]), self.H[ids[top[i]]].reshape(M, M, M).astype(np.int64)) for i, _, _ in got])
                self.live[[ids[top[i]] for i, _, _ in got]] = False
                gone = set(D["idx"][~use].tolist()); base = len(self.res) - len(res)
                self.res = self.res[:base] + [r for j, r in enumerate(res) if j not in gone]
                note["adopted"] = [(str(self.txt[ids[top[i]]]), round(e, 1), n, int(ids[top[i]])) for i, e, n in got]
                if self.refile and self.tabulate and self.filed:
                    Df = evid14.prep(np.array([f[0] for f in self.filed]), np.array([f[1] for f in self.filed]), drop_affine=False)
                    gone = np.zeros(len(self.filed), bool)
                    for i, _, _ in got:
                        ns, st = evid14.survivors(self.H[ids[top[i]]].reshape(M, M, M).astype(np.int64), Df); steps += st; self.search_steps += st
                        gone[Df["idx"][(ns > 0) & (Df["R"] >= 5)]] = True
                    self.filed = [f for f, g in zip(self.filed, gone) if not g]; self.TB = tab13.Tables(); note["refiled"] = [int(gone.sum()), len(self.filed)]
                    for uu, pp in self.filed:
                        cells = tab13.cells_of(uu, pp)
                        if cells:
                            self.TB.add(cells)
                    self._experts()
            note["steps"] = float(steps)
        note["seconds"] = round(time.time() - t0, 1); self.search_sec += time.time() - t0; self.journal.append(note)
