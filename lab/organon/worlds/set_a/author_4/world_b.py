"""World B: the Ostrel sink. One working shift per episode, sixteen bells to a shift."""
import numpy as np


class World:
    def __init__(self, seed, variant=0):
        self._seed = int(seed)
        self._variant = int(variant)
        self.rng = np.random.default_rng(self._seed)
        v = np.random.default_rng(5200 + self._variant)          # numbers depend on the variant only
        s = v.uniform(0.8, 1.2, 5) if self._variant else np.ones(5)
        e = v.uniform(0.85, 1.15, 2) if self._variant else np.ones(2)
        self.mark = 40.0 * s[0]        # the painted high mark: a reference stock, not a limit
        self.morning = 20.0 * s[1]     # stock at the first bell of every shift
        self.full_draw = 5.0 * s[2]    # tailflow per bell, gate at 1, stock at the mark, clean bed
        self.weep = 2.5 * s[3]         # sideflow per bell through the old wall, stock at the mark
        self.bed_spread = 0.25 * s[4]  # shift-to-shift spread of the bed's openness (log scale)
        self.bend = 1.6 * e[0]         # how steeply the tail draw rises with the stock
        self.steep = 3.0 * e[1]        # how steeply the wall weeps as the stock rises
        self.stock = self.morning
        self.bed = 1.0
        self._logs = None

    def manual(self):
        return {
            "name": "Ostrel sink",
            "story": "At Ostrel the brine from the upper works is pumped into a covered sink. It "
                     "leaves through a gated bed of gravel into the tail race, and some finds its "
                     "way through the old side wall into a gutter. Nobody can see into the sink. "
                     "Each bell the crew sets the pump rate (tuns per bell), the gate setting and "
                     "the speed of the rake that turns over the weed screen. Two meters are read "
                     "each bell: the tailflow below the gate and the sideflow in the gutter (both "
                     "in tuns per bell). A shift is sixteen bells; the sink is brought back to its "
                     "morning mark and the bed is re-laid between shifts. The yard books of "
                     "earlier shifts are available as logs.",
            "claims": [
                "Opening the gate wider makes the tailflow reading fall in that same bell.",
                "The rake speed has no bearing on either meter.",
            ],
            "controls": [
                {"name": "pump", "lo": 0.0, "hi": 4.0, "deploy_lo": 0.0, "deploy_hi": 6.0},
                {"name": "gate", "lo": 0.2, "hi": 1.0, "deploy_lo": 0.2, "deploy_hi": 1.4},
                {"name": "rake", "lo": 0.0, "hi": 1.0, "deploy_lo": 0.0, "deploy_hi": 1.0},
            ],
            "observables": ["tailflow", "sideflow"],
            "horizon": 16,
            "budget": 224,
            "n_log_episodes": 40,
            "objective": None,
        }

    def reset(self):
        z = float(np.clip(self.rng.normal(0.0, 1.0), -1.6, 1.6))
        self.bed = float(np.exp(self.bed_spread * z))            # hidden, one draw per shift
        self.stock = self.morning

    def step(self, u, clean=False):
        pump, gate, _rake = [float(x) for x in u]
        fill = self.stock / self.mark
        tail = self.bed * self.full_draw * gate * fill ** self.bend
        side = self.weep * fill ** self.steep
        self.stock = self.stock + pump - tail - side
        z = self.rng.normal(0.0, 1.0, 2)                         # always two draws
        if clean:
            return [float(tail), float(side)]
        return [float(tail + (0.015 + 0.015 * tail) * z[0]),
                float(side + (0.015 + 0.02 * side) * z[1])]

    def logs(self):
        if self._logs is None:
            man = self.manual()
            T = man["horizon"]
            twin = World(seed=self._seed * 7919 + 202, variant=self._variant)
            r = np.random.default_rng(self._seed * 31 + 88)
            out = []
            for _ in range(man["n_log_episodes"]):
                twin.reset()
                # the old crew could feel how tight the bed was and set the gate by it
                base = 0.58 * twin.bed ** -0.40 * float(np.exp(0.04 * r.normal()))
                us, ys = [], []
                pump, rake, left = 0.0, 0.0, 0
                for _t in range(T):
                    if left == 0:
                        pump = float(r.uniform(0.5, 3.5))
                        rake = float(r.uniform(0.0, 1.0))
                        left = int(r.integers(2, 6))
                    left -= 1
                    gate = float(np.clip(base + 0.02 * r.normal(), 0.2, 1.0))
                    u = [pump, gate, rake]
                    us.append(u)
                    ys.append(twin.step(u))
                out.append({"u": us, "y": ys})
            self._logs = out
        return self._logs

    def truth(self):
        return {
            "edges": {
                "pump": {"tailflow": True, "sideflow": True},
                "gate": {"tailflow": True, "sideflow": True},
                "rake": {"tailflow": False, "sideflow": False},
            },
            "memory": True,
            "hidden_variation": True,
            "logs_confounded": True,
            "regime_switch": False,
            "false_claims": [True, False],
            "description": (
                "A hidden stock S starts every shift at the same morning mark. Each bell, with f = S/mark, "
                "tailflow = bed*full_draw*gate*f^bend and sideflow = weep*f^steep (two smooth power laws, "
                "the side one much steeper; there is no lip and no threshold), then S <- S + pump - tailflow "
                "- sideflow. bed is a hidden openness factor drawn once per shift (log-normal); it scales "
                "the tailflow only. The rake does nothing. Meter noise grows with the reading. In the logs "
                "the old crew set the gate wider on shifts with a tight bed (gate ~ bed^-0.40), so across "
                "logged shifts a wider gate goes with a smaller tailflow although opening the gate raises "
                "the tailflow at once."),
        }


# ---------------------------------------------------------------- reference solver

def _simplex_min(fun, x0, scale, iters=200):
    x0 = np.asarray(x0, float)
    n = len(x0)
    pts = [x0] + [x0 + np.eye(n)[i] * scale[i] for i in range(n)]
    vals = [fun(p) for p in pts]
    for _ in range(iters):
        order = np.argsort(vals)
        pts = [pts[i] for i in order]
        vals = [vals[i] for i in order]
        cen = np.mean(pts[:-1], axis=0)
        ref = cen + (cen - pts[-1])
        fr = fun(ref)
        if fr < vals[0]:
            ex = cen + 2.0 * (cen - pts[-1])
            fe = fun(ex)
            if fe < fr:
                pts[-1], vals[-1] = ex, fe
            else:
                pts[-1], vals[-1] = ref, fr
        elif fr < vals[-2]:
            pts[-1], vals[-1] = ref, fr
        else:
            con = cen + 0.5 * (pts[-1] - cen)
            fc = fun(con)
            if fc < vals[-1]:
                pts[-1], vals[-1] = con, fc
            else:
                pts = [pts[0]] + [pts[0] + 0.5 * (p - pts[0]) for p in pts[1:]]
                vals = [vals[0]] + [fun(p) for p in pts[1:]]
    i = int(np.argmin(vals))
    return pts[i], vals[i]


def _run_model(glob, strength, U):
    """Tailflow and sideflow for a vector of candidate bed strengths."""
    bend, steep, seep, morning = glob
    k = np.asarray(strength, float)
    stock = np.full(k.shape, float(morning))
    tail = np.zeros((len(U), len(k)))
    side = np.zeros((len(U), len(k)))
    for t in range(len(U)):
        s = np.maximum(stock, 1e-9)                              # only to keep a bad trial value finite
        tail[t] = k * U[t, 1] * s ** bend
        side[t] = seep * s ** steep
        stock = stock + U[t, 0] - tail[t] - side[t]
    return tail, side


def _best_strength(glob, U, Y):
    """Profile the per-shift bed strength: the value that best explains the readings so far."""
    n = len(Y)
    kept = np.concatenate([[0.0], np.cumsum(U[:n, 0] - Y[:, 0] - Y[:, 1])[:-1]])
    stock = np.maximum(glob[3] + kept, 0.05 * glob[3])           # what the meters say was in the sink
    first = max(float(np.median(Y[:, 0] / (U[:n, 1] * stock ** glob[0]))), 1e-9)
    grid = first * np.geomspace(0.6, 1.7, 23)
    best_k, best_s = grid[0], np.inf
    for _ in range(4):
        tail, side = _run_model(glob, grid, U[:n])
        sse = ((tail - Y[:, 0:1]) ** 2).sum(0) + ((side - Y[:, 1:2]) ** 2).sum(0)
        sse = np.where(np.isfinite(sse), sse, np.inf)
        i = int(np.argmin(sse))
        best_k, best_s = float(grid[i]), float(sse[i])
        a = grid[max(i - 1, 0)]
        b = grid[min(i + 1, len(grid) - 1)]
        grid = np.linspace(a, b, 15)
    return best_k, best_s


def reference_solver(lab):
    """Knows the form of the law; every number comes from trial shifts."""
    man = lab.manual()
    T = man["horizon"]
    lo = np.array([c["lo"] for c in man["controls"]], float)
    hi = np.array([c["hi"] for c in man["controls"]], float)
    rng = np.random.default_rng(0)
    shifts = []

    def run(seq):
        seq = np.clip(np.asarray(seq, float), lo, hi)
        lab.reset()
        ys = [lab.step(seq[t]) for t in range(T)]
        shifts.append((seq, np.asarray(ys, float)))

    mid = 0.5 * (lo + hi)
    fill = np.array([hi[0], lo[1], mid[2]])
    empty = np.array([lo[0], hi[1], mid[2]])
    run([fill] * 8 + [empty] * (T - 8))
    run([empty] * 6 + [fill] * (T - 6))
    run([fill] * 5 + [np.array([hi[0], g, mid[2]]) for g in np.linspace(lo[1], hi[1], 6)]
        + [np.array([mid[0], hi[1], mid[2]])] * (T - 11))
    for _ in range(5):
        seq = []
        while len(seq) < T:
            u = rng.uniform(lo, hi)
            seq += [u] * int(rng.integers(2, 5))
        run(seq[:T])

    # a first guess from the books alone: the stock is the morning mark plus what the meters say was kept
    kept = [np.concatenate([[0.0], np.cumsum(U[:, 0] - Y[:, 0] - Y[:, 1])[:-1]]) for U, Y in shifts]
    allk = np.concatenate(kept)
    side = np.concatenate([Y[:, 1] for _, Y in shifts])
    big = side > 0.15 * side.max()
    best = (np.inf, None)
    span = float(allk.max() - allk.min())
    for m in np.linspace(-allk.min() + 0.03 * span, -allk.min() + 3.0 * span, 240):
        X = np.column_stack([np.ones(big.sum()), np.log(m + allk[big])])
        coef, *_ = np.linalg.lstsq(X, np.log(side[big]), rcond=None)
        sse = float(((X @ coef - np.log(side[big])) ** 2).sum())
        if sse < best[0]:
            best = (sse, (float(m), float(coef[0]), float(coef[1])))
    m0, logc0, steep0 = best[1]
    rows, rhs = [], []
    for j, (U, Y) in enumerate(shifts):
        ok = Y[:, 0] > 0.05 * max(float(Y[:, 0].max()), 1e-9)
        for t in np.flatnonzero(ok):
            r = np.zeros(len(shifts) + 1)
            r[j] = 1.0
            r[-1] = np.log(m0 + kept[j][t])
            rows.append(r)
            rhs.append(np.log(Y[t, 0] / U[t, 1]))
    coef, *_ = np.linalg.lstsq(np.asarray(rows), np.asarray(rhs), rcond=None)
    bend0 = float(np.clip(coef[-1], 0.3, 6.0))

    def unpack(th):
        return (float(np.exp(th[0])), float(np.exp(th[1])), float(np.exp(th[2])), float(np.exp(th[3])))

    def loss(th):
        glob = unpack(th)
        return sum(_best_strength(glob, U, Y)[1] for U, Y in shifts)

    th0 = [np.log(bend0), np.log(max(steep0, 0.3)), logc0, np.log(m0)]
    th, _ = _simplex_min(loss, th0, [0.03, 0.03, 0.1, 0.03], iters=220)
    glob = unpack(th)

    def predict(hist_u, hist_y, future_u):
        hu = np.asarray(hist_u, float)
        hy = np.asarray(hist_y, float)
        fu = np.asarray(future_u, float)
        k, _ = _best_strength(glob, hu, hy)
        tail, side = _run_model(glob, np.array([k]), np.vstack([hu, fu]))
        return np.column_stack([tail[len(hu):, 0], side[len(hu):, 0]])

    return predict
