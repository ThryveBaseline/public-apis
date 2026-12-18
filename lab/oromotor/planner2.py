"""Planner v2: three repairs to v1.1 (planner.py, which stays unchanged).

1. Library-wide identifiability precheck, before any action.
   For every pair of mechanisms (m1, m2) in the library and the candidates, the planner
   simulates noiseless readings of the one-mechanism family m1 at two sizes, under the
   largest design it could run (the passive record and every available action once, while
   the budget lasts). It then fits the family m2 to those readings, with its own parameters
   and every episode's initial state free. The misfit left is the noncentrality of m2 when
   m1 is true. If the detection power is below ED_MIN in both directions at both sizes, the
   two mechanisms are practically equivalent on this domain: this noise, these actions,
   each action once, these sizes. The result is library-relative and domain-relative, and
   says so in every verdict that uses it.
   A SELECT whose family contains a mechanism with practical equivalents becomes an ABSTAIN
   listing every variant. An ABSTAIN's list is widened the same way. Equivalence is used
   pair by pair, never closed transitively.

2. Mutual equivalence instead of union-find.
   Survivors end in ABSTAIN only when every pair of them is inseparable by every available
   action (confirmed by full re-fits). Otherwise the planner chooses the action with the
   highest mean detection power over the separable pairs, per unit cost. If the budget runs
   out first, it says so.

3. Severity in confirmation.
   v1.1 drops an adequate larger family when the smaller one nested in it fits about as
   well, then confirms the sole survivor on the most novel action. v2 confirms it on the
   action most likely to expose the dropped families: the highest power, per unit cost, of
   any dropped family against the survivor. Only if no dropped family exists does it fall
   back to novelty. A dropped family that no available action can separate from the survivor
   is listed in the verdict as an alternative.

Everything else (fitting, adequacy, closure, pruning, extension, NONE) is v1.1's code.
"""
import itertools
import math

import numpy as np

import planner as P1
from planner import ED_MIN, EXT_ROUNDS, Planner

SIZES = (1.0, 2.0)   # precheck sizes, in units of each parameter's scale
_PRE_CACHE = {}      # the precheck depends on the domain only, not on the case: computed once per process


class Planner2(Planner):
    def __init__(self, world, budget=None):
        super().__init__(world, budget)
        self.equiv = {}            # mechanism -> set of practically equivalent mechanisms
        self.pre_rows = []         # precheck table

    # ---------------- 1. precheck ----------------
    def _full_design(self):
        acts, spent = [], 0
        for a in sorted(self.w.actions, key=lambda x: (self.w.actions[x], list(self.w.actions).index(x))):
            if spent + self.w.actions[a] <= self.budget:
                acts.append(a); spent += self.w.actions[a]
        return [self.w.passive] + acts

    def _theta_at(self, fam, size):
        th = []
        for nm, null, scale, init in self.w.param_spec(fam):
            th.append(init if null is None else null + size * scale)
        return np.array(th, float)

    def _noiseless(self, fam, theta, design):
        out = []
        for a in design:
            nu = self.w.nu_init(fam, theta, a, None)
            y = self.w.simulate(fam, theta[None, :], nu[None, :], a)[0]
            y = np.where(self.w.channels(a)[None, :], y, np.nan)
            out.append((a, y))
        return out

    def _detect(self, f):
        """Power of the absolute adequacy test to reject a fit whose ss is pure noncentrality."""
        n = max(f.n - f.k, 1)
        tot = P1.phi((f.ss - P1.Z_TOT * math.sqrt(2 * n)) / math.sqrt(2 * n + 4 * f.ss))
        ep = max(P1.phi((s - P1.Z_EP * math.sqrt(2 * m)) / math.sqrt(2 * m + 4 * s))
                 for s, m in zip(f.ss_ep, f.n_ep))
        return max(tot, ep)

    def precheck(self):
        mechs = []
        for m in list(self.w.library) + [x for c in self.w.candidates for x in c]:
            if m not in mechs:
                mechs.append(m)
        design = self._full_design()
        key = (type(self.w).__name__, tuple(mechs), tuple(design), self.budget)
        if key in _PRE_CACHE:
            self.equiv, self.pre_rows = _PRE_CACHE[key][0], list(_PRE_CACHE[key][1])
            return self.equiv
        power = {}
        for m1 in mechs:
            for size in SIZES:
                fam1 = (m1,)
                data = self._noiseless(fam1, self._theta_at(fam1, size), design)
                for m2 in mechs:
                    if m2 == m1:
                        continue
                    f = self.fit((m2,), data=data)
                    pw = self._detect(f)
                    power[(m1, m2, size)] = pw
                    self.pre_rows.append(dict(true=m1, rival=m2, size=size, noncentrality=round(f.ss, 4),
                                              power=round(pw, 4), design=">".join(design)))
        self.equiv = {m: set() for m in mechs}
        for m1, m2 in itertools.combinations(mechs, 2):
            if all(power[(a, b, s)] < ED_MIN for a, b in ((m1, m2), (m2, m1)) for s in SIZES):
                self.equiv[m1].add(m2); self.equiv[m2].add(m1)
        _PRE_CACHE[key] = (self.equiv, list(self.pre_rows))
        return self.equiv

    def variants(self, fam):
        """Every family obtained by swapping mechanisms for practical equivalents (pairwise only)."""
        opts = [sorted({m} | self.equiv.get(m, set())) for m in fam]
        out = set()
        for c in itertools.product(*opts):
            if len(set(c)) == len(c):
                out.add(tuple(sorted(c)))
        return sorted(out) or [tuple(fam)]

    def _equiv_note(self, fams):
        pairs = sorted({"%s~%s" % tuple(sorted((m, e))) for f in fams for m in f for e in self.equiv.get(m, ())})
        return ("practically equivalent on this domain (library precheck, each action once): " + ",".join(pairs)) if pairs else ""

    # ---------------- 2. mutual equivalence ----------------
    def _separations(self, S, untried):
        pw = {a: self._pair_power(S, a) for a in untried}
        sep, checked = {}, {}
        for i, j in itertools.combinations(S, 2):
            s = max([max(pw[a][(i, j)], pw[a][(j, i)]) for a in untried] or [0.0])
            if s < ED_MIN:
                full = [self._pair_power([i, j], a, full=True) for a in untried]
                s = max([max(f[(i, j)], f[(j, i)]) for f in full] or [0.0])
                checked[(i, j)] = s
            sep[(i, j)] = s
        return sep, pw, checked

    # ---------------- 3. severity ----------------
    def _severe_action(self, u, pruned, untried):
        best, best_v, table = None, -1.0, {}
        for a in untried:
            pw = self._pair_power([u] + list(pruned), a)
            v = max([pw[(p, u)] for p in pruned] or [0.0])
            table[a] = v
            score = v / max(self.w.actions[a], 1e-9)
            if score > best_v:
                best, best_v = a, score
        return best, table

    # ---------------- main loop ----------------
    def run(self, max_steps=20):
        w = self.w
        for fam in w.candidates:
            self.pool[fam] = dict(post_hoc=False, created=0)
        self.precheck()
        for m, es in sorted(self.equiv.items()):
            for e in sorted(es):
                if m < e:
                    self.rows_a.append(dict(step=-1, action_id="*", cost="", expected_discrimination="",
                                            chosen=0, purpose="precheck equivalent %s~%s" % (m, e)))
        self._execute(w.passive)
        ext_rounds = 0
        unique_since = None
        verdict = None
        for step in range(max_steps):
            self._refit_all()
            S, pruned = self._survivors()
            for _ in range(2):
                if not self._close(S):
                    break
                S, pruned = self._survivors()
            tried = [a for a, _ in self.data]
            untried = [a for a in w.actions if a not in tried and self.spent + w.actions[a] <= self.budget]
            self.trace.append(dict(step=step, data=len(self.data), spent=self.spent,
                                   survivors=[w.name(s) for s in S], pruned=[w.name(s) for s in pruned],
                                   z={w.name(k): round(f.z, 2) for k, f in self.fits.items()}))
            if not S:
                if ext_rounds < EXT_ROUNDS:
                    ext_rounds += 1
                    base = sorted(self.fits, key=lambda k: self.fits[k].z)[:2]
                    for b in base:
                        for m in w.library:
                            if m in b:
                                continue
                            fam = w.extend(b, m)
                            if fam not in self.pool:
                                self.pool[fam] = dict(post_hoc=True, created=len(self.data))
                    self._record_candidates(step, None)
                    continue
                self._record_candidates(step, None)
                best = sorted(self.fits, key=lambda k: self.fits[k].z)[:3]
                verdict = dict(verdict="NONE", alternatives="|".join(w.name(b) for b in best),
                               abstain_reason="no candidate or extension adequate (best z=%.1f)" % self.fits[best[0]].z)
                break
            if len(S) == 1:
                u = S[0]
                if unique_since is None or unique_since[0] != u:
                    unique_since = (u, len(self.data))
                if len(self.data) > unique_since[1]:
                    fam, note = self._simplify(u)
                    self._record_candidates(step, None)
                    # dropped families no remaining action could separate stay listed
                    keep = []
                    for p in pruned:
                        if untried:
                            sep, _, _ = self._separations([fam, p], untried)
                            if max(sep.values()) >= ED_MIN:
                                continue
                        keep.append(p)
                    var = self.variants(fam)
                    if len(var) > 1:
                        verdict = dict(verdict="ABSTAIN", alternatives="|".join(w.name(v) for v in var),
                                       abstain_reason=self._equiv_note([fam]), note=";".join(note),
                                       post_hoc=int(self.pool[u]["post_hoc"]))
                    else:
                        verdict = dict(verdict=w.name(fam), alternatives="|".join(w.name(p) for p in keep),
                                       abstain_reason="", note=";".join(note),
                                       post_hoc=int(self.pool[u]["post_hoc"]))
                    break
                if not untried:
                    self._record_candidates(step, None)
                    var = self.variants(u)
                    verdict = dict(verdict="ABSTAIN", alternatives="|".join(w.name(v) for v in var),
                                   abstain_reason="sole survivor not confirmed on fresh data (budget)")
                    break
                if pruned:
                    a, table = self._severe_action(u, pruned, untried)
                    purpose = "confirmation (severity against %s)" % ",".join(w.name(p) for p in pruned)
                    for x in untried:
                        self.rows_a.append(dict(step=step, action_id=x, cost=w.actions[x],
                                                expected_discrimination=round(table[x], 4), chosen=int(x == a),
                                                purpose=purpose))
                else:
                    a = max(untried, key=lambda x: (w.novelty(x, tried) / max(w.actions[x], 1e-9), -untried.index(x)))
                    self.rows_a.append(dict(step=step, action_id=a, cost=w.actions[a], expected_discrimination="",
                                            chosen=1, purpose="confirmation (novelty; nothing dropped)"))
                self._record_candidates(step, a)
                self._execute(a)
                continue
            unique_since = None
            if not untried:
                self._record_candidates(step, None)
                alts = sorted({v for s in S for v in self.variants(s)})
                verdict = dict(verdict="ABSTAIN", alternatives="|".join(w.name(v) for v in alts),
                               abstain_reason="budget exhausted with several adequate candidates")
                break
            sep, pw, checked = self._separations(S, untried)
            separable = [p for p, s in sep.items() if s >= ED_MIN]
            if not separable:
                for (i, j), s in checked.items():
                    self.rows_a.append(dict(step=step, action_id="*", cost="", expected_discrimination=round(s, 4),
                                            chosen=0, purpose="equivalence check %s~%s" % (w.name(i), w.name(j))))
                self._record_candidates(step, None)
                alts = sorted({v for s in S for v in self.variants(s)})
                reason = "every pair of survivors inseparable under every available action"
                extra = self._equiv_note(S)
                verdict = dict(verdict="ABSTAIN", alternatives="|".join(w.name(v) for v in alts),
                               abstain_reason=reason + ("; " + extra if extra else ""))
                break
            eds = {}
            for a in untried:
                vals = [max(pw[a][(i, j)], pw[a][(j, i)]) for i, j in separable]
                eds[a] = float(np.mean(vals)) if vals else 0.0
            best = max(untried, key=lambda x: (eds[x] / max(w.actions[x], 1e-9), -untried.index(x)))
            for a in untried:
                self.rows_a.append(dict(step=step, action_id=a, cost=w.actions[a],
                                        expected_discrimination=round(eds[a], 4), chosen=int(a == best),
                                        purpose="discrimination (separable pairs: %d of %d)" % (len(separable), len(sep))))
            self._record_candidates(step, best)
            self._execute(best)
        if verdict is None:
            verdict = dict(verdict="ABSTAIN", alternatives="", abstain_reason="step limit")
        verdict["cost_spent"] = self.spent
        verdict["actions"] = ">".join(a for a, _ in self.data)
        self.verdict = verdict
        return verdict
