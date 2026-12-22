"""ARC-13 tables: first-order laws the language cannot express, tabulated from fully observed transitions.

A sequence shows a transition (x, u) -> x' wherever two consecutive states are revealed. The caller decides which
sequences are filed (tool13 files those that end on the top rung, or with a table in charge). A sequence joins the
table it agrees with on at least `agree` cells, with at most one conflict for every `slack` agreements (against
the majority vote of each cell); otherwise it
starts a table of its own. Tables that agree with each other by the same test are merged."""
import numpy as np

M = 7


def cells_of(u, po):
    """(cell index x * 7 + u, next x) for each fully observed transition; None if the sequence contradicts
    itself as a first-order law."""
    seen = {}
    for t in range(1, len(u) - 1):
        if po[t] < M and po[t + 1] < M:
            k = int(po[t]) * M + int(u[t]); v = int(po[t + 1])
            if seen.setdefault(k, v) != v:
                return None
    return seen


class Tables:
    def __init__(self, agree=2, slack=6, cap=6000):
        self.agree = agree; self.slack = slack; self.V = np.zeros((cap, M * M, M), np.int32); self.maj = np.full((cap, M * M), -1, np.int8)
        self.nseq = np.zeros(cap, int); self.n = 0; self.ids = np.zeros(cap, int); self.next_id = 0

    def _refresh(self, i):
        v = self.V[i]; self.maj[i] = np.where(v.sum(1) > 0, v.argmax(1), -1)

    def _drop(self, j):
        last = self.n - 1
        if j != last:
            self.V[j] = self.V[last]; self.maj[j] = self.maj[last]; self.nseq[j] = self.nseq[last]; self.ids[j] = self.ids[last]
        self.V[last] = 0; self.maj[last] = -1; self.nseq[last] = 0; self.n -= 1

    def add(self, cells, tag=None, into=None):
        """Adds one sequence's transitions. Returns the id of the table it joined or started. `into` names a table
        to join without the test (used when that table already explained the sequence)."""
        if not cells or self.n >= len(self.V) - 1:
            return None
        idx = np.fromiter(cells.keys(), int); val = np.fromiter(cells.values(), int)
        i = None
        if into is not None:
            hit = np.where(self.ids[:self.n] == into)[0]; i = int(hit[0]) if len(hit) else None
        if i is None and self.n:
            got = self.maj[:self.n][:, idx]; ag = (got == val).sum(1); co = ((got >= 0) & (got != val)).sum(1)
            ok = np.where((co * self.slack <= ag) & (ag >= self.agree))[0]
            if len(ok):
                i = int(ok[np.lexsort((self.nseq[ok], ag[ok] - co[ok]))[-1]])
        if i is None:
            i = self.n; self.n += 1; self.ids[i] = self.next_id; self.next_id += 1
        self.V[i, idx, val] += 1; self.nseq[i] += 1; self._refresh(i)
        while True:                                          # merge whatever now agrees with table i
            a = self.maj[i]; b = self.maj[:self.n]; both = (b >= 0) & (a >= 0)[None]
            ag = (both & (b == a[None])).sum(1); co = (both & (b != a[None])).sum(1); ag[i] = 0
            ok = np.where((co * self.slack <= ag) & (ag >= self.agree))[0]
            if not len(ok):
                break
            j = int(ok[0]); self.V[i] += self.V[j]; self.nseq[i] += self.nseq[j]; self._refresh(i)
            keep = int(self.ids[i]); self._drop(j); i = int(np.where(self.ids[:self.n] == keep)[0][0])
        return int(self.ids[i])
