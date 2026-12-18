"""Hidden-mechanism discovery and intervention planner (numpy only).

The planner knows nothing about motors. A world adapter supplies candidate mechanism
families, a simulator, actions with costs and a way to execute an action on the hidden
system (see motor.py for the adapter interface).

Loop:
  1. Fit every live family to all data (Levenberg-Marquardt, finite-difference Jacobian,
     per-episode nuisance initial states, multi-start on circular nuisances).
  2. Absolute adequacy: total and per-episode chi-square z-scores against the known noise.
  3. Closure and nested pruning: the common sub-family of any two survivors is fitted too;
     then a family whose extra mechanisms do not improve the fit beyond the 0.99
     chi-square quantile of its extra parameters is dropped.
  4. No adequate family -> insufficiency: add one-mechanism extensions of the two least
     bad families (at most two rounds); still none -> verdict NONE.
  5. One adequate family -> it must survive one more action executed after it became the
     only survivor (it is never accepted on the data that eliminated its rivals).
  6. Several -> group survivors that no available action can separate (pairwise detection
     power below ED_MIN for every action, confirmed by full re-fits) into classes. One class
     left -> verdict ABSTAIN (equivalent). Otherwise choose the action with the highest mean
     detection power over pairs from different classes, per unit cost.
     Detection power of truth i against rival j: from the extra misfit j would show if i were
     true, after j re-fits all its parameters and the new episode's initial state.
     Pairs are not weighted by fit quality: a rival stays live until the absolute test
     rejects it.
Outputs the shared TSV boundary: candidate_id, predicted_observation, residual, uncertainty;
action_id, cost, expected_discrimination; verdict, alternatives, abstain_reason.
"""
import math
import numpy as np

Z_TOT = 4.0        # total chi-square z limit for adequacy
Z_EP = 4.5         # per-episode chi-square z limit for adequacy
ED_MIN = 0.05      # below this no available action separates the survivors
EXT_ROUNDS = 2     # insufficiency rounds (one mechanism added per round)
LM_ITERS = 40
NGRID = 8          # grid points for circular nuisance initialisation


def chi2_q99(k):
    k = max(int(k), 1)
    return k * (1 - 2 / (9 * k) + 2.3263 * math.sqrt(2 / (9 * k))) ** 3


def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


class Fit:
    pass


class Planner:
    def __init__(self, world, budget=None):
        self.w = world
        self.budget = world.budget if budget is None else budget
        self.data = []                     # [(action, obs (n, C))]
        self.spent = 0
        self.pool = {}                     # fam -> dict(post_hoc, created)
        self.fits = {}
        self.rows_c, self.rows_a = [], []
        self.trace = []

    # ---------------- fitting ----------------
    def _steps(self, fam):
        spec = self.w.param_spec(fam)
        return np.array([1e-4 * s[2] for s in spec]), 1e-4 * self.w.nu_scale()

    def _episode(self, fam, theta, nu, action, y, jac):
        """Residual vector (and Jacobian columns for theta, free nu) of one episode."""
        hth, hnu = self._steps(fam)
        free = self.w.nu_free(fam)
        TH = [theta]; NU = [nu]
        if jac:
            for k in range(len(theta)):
                t2 = theta.copy(); t2[k] += hth[k]; TH.append(t2); NU.append(nu)
            for q in free:
                n2 = nu.copy(); n2[q] += hnu[q]; TH.append(theta); NU.append(n2)
        pred = self.w.simulate(fam, np.array(TH).reshape(len(TH), len(theta)), np.array(NU), action)
        mask = np.isfinite(y)
        sig = self.w.sigma[None, :]
        r = ((pred[0] - y) / sig)[mask]
        if not jac:
            return r, None
        h = np.concatenate([hth, hnu[free]])
        Jc = ((pred[1:] - pred[0][None]) / sig[None])[:, mask] / h[:, None]
        return r, Jc.T

    def _assemble(self, fam, theta, nus, data, jac=True):
        P = len(theta); free = self.w.nu_free(fam); S = len(free); E = len(data)
        rs, Js = [], []
        for e, (a, y) in enumerate(data):
            r, J = self._episode(fam, theta, nus[e], a, y, jac)
            rs.append(r)
            if jac:
                full = np.zeros((len(r), P + S * E))
                full[:, :P] = J[:, :P]
                full[:, P + S * e:P + S * (e + 1)] = J[:, P:]
                Js.append(full)
        r = np.concatenate(rs)
        return r, (np.vstack(Js) if jac else None), [len(x) for x in rs], rs

    def _apply(self, fam, theta, nus, step):
        P = len(theta); free = self.w.nu_free(fam); S = len(free)
        th = self.w.clip(fam, theta + step[:P])
        out = []
        for e, nu in enumerate(nus):
            n2 = nu.copy(); n2[free] += step[P + S * e:P + S * (e + 1)]; out.append(n2)
        return th, out

    def _phase_grid(self, fam, theta, nus, data, only=None):
        """Set each circular nuisance of each episode to the best of NGRID values."""
        circ = self.w.nu_circular(fam)
        if not circ:
            return nus
        nus = [n.copy() for n in nus]
        for e, (a, y) in enumerate(data):
            if only is not None and e not in only:
                continue
            for q in circ:
                grid = np.linspace(0, 2 * np.pi, NGRID, endpoint=False)
                NU = np.tile(nus[e], (NGRID, 1)); NU[:, q] = grid
                pred = self.w.simulate(fam, np.tile(theta, (NGRID, 1)).reshape(NGRID, len(theta)), NU, a)
                m = np.isfinite(y)
                ss = [np.sum((((p - y) / self.w.sigma[None, :])[m]) ** 2) for p in pred]
                nus[e][q] = grid[int(np.argmin(ss))]
        return nus

    def _lm(self, fam, theta, nus, data):
        theta = self.w.clip(fam, theta.copy()); nus = [n.copy() for n in nus]
        lam = 1e-3
        r, J, ns, rs = self._assemble(fam, theta, nus, data)
        ss = float(r @ r)
        for _ in range(LM_ITERS):
            A = J.T @ J; g = J.T @ r
            D = np.diag(A).copy(); D[D <= 0] = 1e-12
            try:
                step = -np.linalg.solve(A + lam * np.diag(D) + 1e-12 * np.eye(len(g)), g)
            except np.linalg.LinAlgError:
                lam *= 10; continue
            th2, nus2 = self._apply(fam, theta, nus, step)
            r2, _, _, _ = self._assemble(fam, th2, nus2, data, jac=False)
            ss2 = float(r2 @ r2)
            if ss2 < ss:
                rel = (ss - ss2) / max(ss, 1e-12)
                theta, nus = th2, nus2
                lam = max(lam / 3, 1e-9)
                r, J, ns, rs = self._assemble(fam, theta, nus, data)
                ss = float(r @ r)
                if rel < 1e-8:
                    break
            else:
                lam *= 4
                if lam > 1e8:
                    break
        f = Fit()
        f.fam, f.theta, f.nus, f.ss, f.r, f.J = fam, theta, nus, ss, r, J
        f.n = len(r)
        f.k = len(theta) + len(self.w.nu_free(fam)) * len(data)
        f.ss_ep = [float(x @ x) for x in rs]
        f.n_ep = ns
        dof = max(f.n - f.k, 1)
        f.z = (ss - dof) / math.sqrt(2 * dof)
        f.z_ep = [(s - n) / math.sqrt(2 * n) for s, n in zip(f.ss_ep, f.n_ep)]
        f.adequate = f.z < Z_TOT and max(f.z_ep) < Z_EP
        f.bic = ss + f.k * math.log(max(f.n, 2))
        return f

    def fit(self, fam, data=None, warm=None):
        data = self.data if data is None else data
        tries = []
        if warm is not None:
            nus = list(warm.nus)
            for e in range(len(nus), len(data)):
                nus.append(self.w.nu_init(fam, warm.theta, data[e][0], data[e][1]))
            new = list(range(len(warm.nus), len(data)))
            tries.append((warm.theta.copy(), self._phase_grid(fam, warm.theta, nus, data, only=new)))
        need_fresh = warm is None
        best = None
        for theta, nus in tries:
            f = self._lm(fam, theta, nus, data)
            if best is None or f.ss < best.ss:
                best = f
        if best is None or not best.adequate:
            need_fresh = True
        if need_fresh:
            for th0 in self.w.starts(fam, data):
                nus = [self.w.nu_init(fam, th0, a, y) for a, y in data]
                nus = self._phase_grid(fam, th0, nus, data)
                f = self._lm(fam, th0, nus, data)
                if best is None or f.ss < best.ss:
                    best = f
        return best

    # ---------------- discrimination ----------------
    def _predict(self, f, action):
        nu = self.w.nu_init(f.fam, f.theta, action, None)
        return self.w.simulate(f.fam, f.theta[None, :], nu[None, :], action)[0]

    def _mimic_lin(self, fi, fj, action, yi):
        """Extra misfit (noncentrality) of family j if i is true, linearised at j's fit."""
        nu = self.w.nu_init(fj.fam, fj.theta, action, yi)
        nu = self._phase_grid(fj.fam, fj.theta, [nu], [(action, yi)])[0]
        r_new, J_new = self._episode(fj.fam, fj.theta, nu, action, yi, True)
        P = len(fj.theta); S = len(self.w.nu_free(fj.fam))
        old = fj.J.shape[1]
        J = np.zeros((len(fj.r) + len(r_new), old + S))
        J[:len(fj.r), :old] = fj.J
        J[len(fj.r):, :P] = J_new[:, :P]
        J[len(fj.r):, old:] = J_new[:, P:]
        r = np.concatenate([fj.r, r_new])
        d, *_ = np.linalg.lstsq(J, -r, rcond=None)
        res = r + J @ d
        return max(float(res @ res) - fj.ss, 0.0), len(r_new)

    def _mimic_full(self, fi, fj, action, yi):
        f2 = self.fit(fj.fam, data=self.data + [(action, yi)], warm=fj)
        return max(f2.ss - fj.ss, 0.0), int(np.isfinite(yi).sum())

    @staticmethod
    def _power(lam, n):
        return phi((lam - Z_EP * math.sqrt(2 * n)) / math.sqrt(2 * n + 4 * lam))

    def _pair_power(self, S, action, full=False):
        """{(i, j): detection power if i is true and j is the rival} for families in S."""
        fits = [self.fits[x] for x in S]
        out = {}
        for fi in fits:
            yi = self._predict(fi, action)
            yi = np.where(self.w.channels(action)[None, :], yi, np.nan)
            for fj in fits:
                if fi is fj:
                    continue
                lam, n = (self._mimic_full if full else self._mimic_lin)(fi, fj, action, yi)
                out[(fi.fam, fj.fam)] = self._power(lam, n)
        return out

    def _classes(self, S, untried):
        """Equivalence classes of survivors under the available actions, and per-action powers."""
        pw = {a: self._pair_power(S, a) for a in untried}
        parent = {x: x for x in S}

        def root(x):
            while parent[x] != x:
                x = parent[x]
            return x

        checked = {}
        for i in S:
            for j in S:
                if i >= j:
                    continue
                sep = max([max(pw[a][(i, j)], pw[a][(j, i)]) for a in untried] or [0.0])
                if sep < ED_MIN:
                    # confirm with full re-fits before treating the pair as equivalent
                    full = [self._pair_power([i, j], a, full=True) for a in untried]
                    sep = max([max(f[(i, j)], f[(j, i)]) for f in full] or [0.0])
                    checked[(i, j)] = sep
                if sep < ED_MIN:
                    parent[root(i)] = root(j)
        cls = {}
        for x in S:
            cls.setdefault(root(x), []).append(x)
        return list(cls.values()), pw, checked

    def _close(self, S):
        """Add the common sub-family of every pair of survivors (fitted, flagged post hoc)."""
        new = []
        for i in S:
            for j in S:
                if i >= j:
                    continue
                inter = tuple(m for m in i if m in j)
                if inter not in self.pool:
                    self.pool[inter] = dict(post_hoc=True, created=len(self.data))
                    self.fits[inter] = self.fit(inter)
                    new.append(inter)
        return new

    # ---------------- bookkeeping ----------------
    def _record_candidates(self, step, next_action):
        for fam, f in self.fits.items():
            if next_action is not None:
                pred = self._predict(f, next_action)
                summ = self.w.summary(pred, next_action)
                unc = self._pred_sd(f, next_action)
            else:
                summ, unc = "", float("nan")
            self.rows_c.append(dict(step=step, candidate_id=self.w.name(fam), predicted_observation=summ,
                                    residual=round(f.z, 3), uncertainty=round(unc, 5),
                                    adequate=int(f.adequate), post_hoc=int(self.pool[fam]["post_hoc"]),
                                    next_action=next_action or ""))

    def _pred_sd(self, f, action):
        """Delta-method sd of the predicted late-window mean current under `action`."""
        P = len(f.theta)
        if P == 0:
            return 0.0
        hth, _ = self._steps(f.fam)
        nu = self.w.nu_init(f.fam, f.theta, action, None)
        TH = np.tile(f.theta, (P + 1, 1))
        for k in range(P):
            TH[k + 1, k] += hth[k]
        pred = self.w.simulate(f.fam, TH, np.tile(nu, (P + 1, 1)), action)
        late = slice(-max(1, pred.shape[1] // 6), None)
        m = pred[:, late, 0].mean(axis=1)
        g = (m[1:] - m[0]) / hth
        cov = np.linalg.pinv(f.J.T @ f.J)[:P, :P]
        return float(math.sqrt(max(g @ cov @ g, 0.0)))

    def _execute(self, action):
        y = self.w.execute(action)
        self.data.append((action, y))
        self.spent += self.w.actions.get(action, 0)

    def _refit_all(self):
        for fam in self.pool:
            self.fits[fam] = self.fit(fam, warm=self.fits.get(fam))

    def _survivors(self):
        S = [fam for fam, f in self.fits.items() if f.adequate]
        drop = set()
        for small in S:
            for big in S:
                if big in drop or small == big or not self.w.nests(small, big):
                    continue
                fs, fb = self.fits[small], self.fits[big]
                if fs.ss - fb.ss < chi2_q99(fb.k - fs.k):
                    drop.add(big)
        return [s for s in S if s not in drop], sorted(drop)

    def _simplify(self, fam):
        changed = True
        note = []
        while changed and len(fam) > 1:
            changed = False
            for m in fam:
                sub = tuple(x for x in fam if x != m)
                f2 = self.fit(sub)
                fb = self.fits.get(fam) or self.fit(fam)
                if f2.adequate and f2.ss - fb.ss < chi2_q99(fb.k - f2.k):
                    note.append("dropped %s" % m)
                    self.pool.setdefault(sub, dict(post_hoc=True, created=len(self.data)))  # v1.1: was missing
                    self.fits[sub] = f2
                    fam = sub; changed = True
                    break
        return fam, note

    # ---------------- main loop ----------------
    def run(self, max_steps=20):
        w = self.w
        for fam in w.candidates:
            self.pool[fam] = dict(post_hoc=False, created=0)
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
                    verdict = dict(verdict=w.name(fam), alternatives="|".join(w.name(p) for p in pruned),
                                   abstain_reason="", note=";".join(note),
                                   post_hoc=int(self.pool[u]["post_hoc"]))
                    break
                if not untried:
                    self._record_candidates(step, None)
                    verdict = dict(verdict="ABSTAIN", alternatives=w.name(u),
                                   abstain_reason="sole survivor not confirmed on fresh data (budget)")
                    break
                a = max(untried, key=lambda x: (w.novelty(x, tried) / max(w.actions[x], 1e-9), -untried.index(x)))
                self.rows_a.append(dict(step=step, action_id=a, cost=w.actions[a], expected_discrimination="",
                                        chosen=1, purpose="confirmation"))
                self._record_candidates(step, a)
                self._execute(a)
                continue
            unique_since = None
            if not untried:
                self._record_candidates(step, None)
                verdict = dict(verdict="ABSTAIN", alternatives="|".join(w.name(s) for s in S),
                               abstain_reason="budget exhausted with several adequate candidates")
                break
            classes, pw, checked = self._classes(S, untried)
            if len(classes) == 1:
                for (i, j), sep in checked.items():
                    self.rows_a.append(dict(step=step, action_id="*", cost="", expected_discrimination=round(sep, 4),
                                            chosen=0, purpose="equivalence check %s~%s" % (w.name(i), w.name(j))))
                self._record_candidates(step, None)
                verdict = dict(verdict="ABSTAIN", alternatives="|".join(w.name(s_) for s_ in S),
                               abstain_reason="observationally equivalent under every available action")
                break
            label = {x: k for k, c in enumerate(classes) for x in c}
            eds = {}
            for a in untried:
                cross = [v for (i, j), v in pw[a].items() if label[i] != label[j]]
                eds[a] = float(np.mean(cross)) if cross else 0.0
            best = max(untried, key=lambda x: (eds[x] / max(w.actions[x], 1e-9), -untried.index(x)))
            for a in untried:
                self.rows_a.append(dict(step=step, action_id=a, cost=w.actions[a],
                                        expected_discrimination=round(eds[a], 4), chosen=int(a == best),
                                        purpose="discrimination"))
            self._record_candidates(step, best)
            self._execute(best)
        if verdict is None:
            verdict = dict(verdict="ABSTAIN", alternatives="", abstain_reason="step limit")
        verdict["cost_spent"] = self.spent
        verdict["actions"] = ">".join(a for a, _ in self.data)
        self.verdict = verdict
        return verdict


def baseline_fixed(world, design):
    """Rival: run a fixed design (all affordable actions in `design` order), pick the lowest BIC
    among the original candidates. Never abstains, never extends."""
    p = Planner(world)
    p._execute(world.passive)
    for a in design:
        if a in world.actions and p.spent + world.actions[a] <= p.budget:
            p._execute(a)
    fits = {fam: p.fit(fam) for fam in world.candidates}
    best = min(fits, key=lambda k: (fits[k].bic, world.candidates.index(k)))
    return dict(verdict=world.name(best), alternatives="", abstain_reason="", cost_spent=p.spent,
                actions=">".join(a for a, _ in p.data),
                bic={world.name(k): round(f.bic, 1) for k, f in fits.items()},
                adequate={world.name(k): int(f.adequate) for k, f in fits.items()})


def write_tsv(path, rows, cols):
    with open(path, "w") as fh:
        fh.write("\t".join(cols) + "\n")
        for r in rows:
            fh.write("\t".join(str(r.get(c, "")) for c in cols) + "\n")
