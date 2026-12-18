"""World C: the Senn Cross relay. One shift per episode, twenty turns to a shift."""
import numpy as np


class World:
    def __init__(self, seed, variant=0):
        self._seed = int(seed)
        self._variant = int(variant)
        self.rng = np.random.default_rng(self._seed)
        v = np.random.default_rng(6300 + self._variant)          # numbers depend on the variant only
        s = v.uniform(0.7, 1.3, 5) if self._variant else np.ones(5)
        n = v.uniform(0.85, 1.15, 3) if self._variant else np.ones(3)
        self.road = 2                    # turns a slip spends on the road from the head office
        self.lift_at = 7.0 * s[0]        # arriving rate at which the side loop cuts in
        self.fall_at = 3.5 * s[1]        # arriving rate at which it drops out again
        self.per_hand = 2.2 * s[2]       # slips a turn the desk clears with one hand
        self.base_age = 0.8 * s[3]       # staleness of a slip that never waited
        self.left_over = 6.0 * s[4]      # largest pile left by the shift before
        self.crowding = 0.75 * n[0]      # extra hands help less and less
        self.throw = 0.9 * n[1]          # share of arrivals sent round the loop per unit of shutter
        self.loop_keep = 0.6 * n[2]      # share of looped slips that reach the terminus
        self.pile = 0.0
        self.loop = False
        self.on_road = [0.0] * self.road
        self._logs = None

    def manual(self):
        return {
            "name": "Senn Cross relay",
            "story": "Slips written at the head office travel by runner to the relay house at "
                     "Senn Cross, are cleared across the desk there and go on by wire to the "
                     "terminus. The house also has an old side loop to the terminus with a "
                     "shutter on it. Each turn the controller fixes the feed (slips handed to the "
                     "runners), the hands on the relay desk (part-hands count as fractions) and "
                     "the shutter setting. Two figures come back each turn: the terminus count "
                     "(slips received) and the staleness stamped at the relay (turns). A shift is "
                     "twenty turns and opens with whatever the last shift left on the desk; the "
                     "road is empty at the start. The design target is the terminus count averaged "
                     "over the shift, with the staleness kept under its limit at every turn.",
            "claims": [
                "A change in the feed is first felt at the terminus two turns later, never sooner.",
                "The shutter setting makes no difference to the terminus count.",
            ],
            "controls": [
                {"name": "feed", "lo": 0.0, "hi": 10.0, "deploy_lo": 0.0, "deploy_hi": 14.0},
                {"name": "hands", "lo": 1.0, "hi": 4.0, "deploy_lo": 1.0, "deploy_hi": 6.0},
                {"name": "shutter", "lo": 0.1, "hi": 0.7, "deploy_lo": 0.1, "deploy_hi": 0.7},
            ],
            "observables": ["terminus", "staleness"],
            "horizon": 20,
            "budget": 360,
            "n_log_episodes": 0,
            "objective": {"weights": {"terminus": 1.0}, "at": "mean", "limits": {"staleness": 4.0}},
        }

    def reset(self):
        self.pile = float(self.rng.uniform(0.0, self.left_over))  # hidden, one draw per shift
        self.loop = False
        self.on_road = [0.0] * self.road

    def step(self, u, clean=False):
        feed, hands, shutter = [float(x) for x in u]
        self.on_road.append(feed)
        arriving = self.on_road.pop(0)
        if arriving >= self.lift_at:
            self.loop = True
        elif arriving <= self.fall_at:
            self.loop = False
        side = self.throw * shutter * arriving if self.loop else 0.0
        room = self.per_hand * hands ** self.crowding
        desk = self.pile + arriving - side
        sent = min(desk, room)
        self.pile = desk - sent
        terminus = sent + self.loop_keep * side
        staleness = self.base_age + self.pile / room
        z = self.rng.normal(0.0, 1.0, 2)                         # always two draws
        if clean:
            return [float(terminus), float(staleness)]
        return [float(terminus + (0.04 + 0.015 * terminus) * z[0]),
                float(staleness + (0.03 + 0.03 * staleness) * z[1])]

    def logs(self):
        return []

    def truth(self):
        return {
            "edges": {
                "feed": {"terminus": True, "staleness": True},
                "hands": {"terminus": True, "staleness": True},
                "shutter": {"terminus": True, "staleness": True},
            },
            "memory": True,
            "hidden_variation": True,
            "logs_confounded": False,
            "regime_switch": True,
            "false_claims": [False, True],
            "description": (
                "The feed reaches the relay two turns later. A side loop cuts in when the arriving rate "
                "reaches lift_at and drops out only when it falls to fall_at (lower): between the two the "
                "loop keeps whatever state it had (hysteresis on the delayed feed). While the loop is in, "
                "a share throw*shutter of the arrivals bypasses the desk and only loop_keep of that share "
                "reaches the terminus; the shutter does nothing while the loop is out. The desk holds a "
                "hidden pile (starting at a random left-over each shift) and clears min(pile + arrivals "
                "to the desk, per_hand*hands^crowding) per turn. terminus = cleared + loop_keep*looped; "
                "staleness = base_age + pile/room after clearing. Reading noise grows with the reading."),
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


def _loop_states(U, road, lift, fall):
    """Arrivals at the relay and the state of the side loop, turn by turn."""
    feed = U[:, 0]
    arr = np.concatenate([np.zeros(road), feed])[:len(feed)]
    on = np.zeros(len(feed), bool)
    state = False
    for t in range(len(feed)):
        if arr[t] >= lift:
            state = True
        elif arr[t] <= fall:
            state = False
        on[t] = state
    return arr, on


def _relay_model(smooth, arr, on, U, pile0):
    """Terminus and staleness for a vector of candidate starting piles."""
    per_hand, crowding, throw, keep, base = smooth
    pile = np.asarray(pile0, float).copy()
    term = np.zeros((len(U), len(pile)))
    stale = np.zeros((len(U), len(pile)))
    for t in range(len(U)):
        side = throw * U[t, 2] * arr[t] if on[t] else 0.0
        room = per_hand * U[t, 1] ** crowding
        desk = pile + arr[t] - side
        sent = np.minimum(desk, room)
        pile = desk - sent
        term[t] = sent + keep * side
        stale[t] = base + pile / room
    return term, stale


def _best_pile(smooth, arr, on, U, Y, wt):
    """Profile the starting pile of one shift against the readings seen so far."""
    n = len(Y)
    room0 = smooth[0] * U[0, 1] ** smooth[1]
    guess = max(Y[0, 0], 0.0) + max(Y[0, 1] - smooth[4], 0.0) * room0
    grid = np.linspace(0.0, 1.6 * guess + 2.0, 25)
    best_p, best_s = 0.0, np.inf
    for _ in range(3):
        term, stale = _relay_model(smooth, arr[:n], on[:n], U[:n], grid)
        sse = (wt[0] * (term - Y[:, 0:1]) ** 2).sum(0) + (wt[1] * (stale - Y[:, 1:2]) ** 2).sum(0)
        i = int(np.argmin(sse))
        best_p, best_s = float(grid[i]), float(sse[i])
        a = grid[max(i - 1, 0)]
        b = grid[min(i + 1, len(grid) - 1)]
        grid = np.linspace(a, b, 13)
    return best_p, best_s


def reference_solver(lab):
    """Knows the form of the law; every number comes from trial shifts."""
    man = lab.manual()
    T = man["horizon"]
    lo = np.array([c["lo"] for c in man["controls"]], float)
    hi = np.array([c["hi"] for c in man["controls"]], float)
    rng = np.random.default_rng(0)
    top = hi[0]                       # the largest feed the lab allows: surely enough to cut the loop in
    shifts = []                       # (controls, readings) of every trial shift

    def blocks(lo_v, hi_v, levels=None):
        seq = []
        while len(seq) < T:
            v = float(rng.choice(levels)) if levels is not None else float(rng.uniform(lo_v, hi_v))
            seq += [v] * int(rng.integers(2, 5))
        return seq[:T]

    def run(seq):
        seq = np.clip(np.asarray(seq, float), lo, hi)
        lab.reset()
        ys = [lab.step(seq[t]) for t in range(T)]
        shifts.append((seq, np.asarray(ys, float)))
        return seq, np.asarray(ys, float)

    # --- stage 1: shifts fed only at nothing or at the top rate, so the loop state is never in doubt
    feed = [0.0] * 4 + [top] * 8 + [0.0] * 3 + [top] * 5
    hands = [hi[1]] * 10 + [0.5 * (lo[1] + hi[1])] * 3 + [0.7 * hi[1]] * 3 + [lo[1]] * 2 + [0.6 * hi[1]] * 2
    shut = [hi[2]] * 9 + [lo[2]] * 4 + [0.5 * (lo[2] + hi[2])] * 3 + [lo[2]] * 2 + [hi[2]] * 2
    U1, Y1 = run(np.column_stack([feed, hands, shut]))
    rise = np.flatnonzero(Y1[4:, 0] > 0.3 * Y1[:, 0].max())
    road = int(rise[0]) if len(rise) else 0
    for _ in range(3):
        f = blocks(0, 0, levels=[0.0, top])
        f[:2] = [0.0, 0.0] if rng.uniform() < 0.5 else f[:2]
        run(np.column_stack([f, blocks(lo[1], hi[1]), blocks(lo[2], hi[2])]))
    n_cal = len(shifts)

    def states_for(U, lift, fall):
        return _loop_states(U, road, lift, fall)

    def total_loss(smooth, lift, fall, wt, which):
        tot = 0.0
        for U, Y in which:
            arr, on = states_for(U, lift, fall)
            tot += _best_pile(smooth, arr, on, U, Y, wt)[1]
        return tot

    # closed-form start for the smooth numbers
    allU = np.vstack([U for U, _ in shifts])
    allY = np.vstack([Y for _, Y in shifts])
    arr_on = [states_for(U, 0.5 * top, 0.5 * top) for U, _ in shifts]
    arr = np.concatenate([a for a, _ in arr_on])
    on = np.concatenate([o for _, o in arr_on])
    st = np.sort(allY[:, 1])
    low = st[:max(4, len(st) // 7)]
    base0 = float(low.mean())
    margin = 4.0 * float(low.std()) + 0.05
    piled = allY[:, 1] > base0 + margin
    prev_piled = np.concatenate([[True], piled[:-1]])
    prev_piled[::T] = True
    looped = allU[:, 2] * arr * on
    best = (np.inf, None)
    for c in np.linspace(0.2, 1.6, 57):
        X = np.column_stack([allU[piled, 1] ** c, looped[piled]])
        coef, *_ = np.linalg.lstsq(X, allY[piled, 0], rcond=None)
        sse = float(((X @ coef - allY[piled, 0]) ** 2).sum())
        if sse < best[0]:
            best = (sse, (float(coef[0]), float(c), float(coef[1])))
    per0, crowd0, kept0 = best[1]
    clear = (~piled) & (~prev_piled) & on & (arr > 0)
    lost0 = float(np.mean((arr[clear] - allY[clear, 0]) / looped[clear])) if clear.sum() >= 3 else kept0
    throw0 = max(kept0 + lost0, 0.05)
    keep0 = float(np.clip(kept0 / throw0, 0.02, 0.98))

    def unpack(th):
        return (float(np.exp(th[0])), float(th[1]), float(np.exp(th[2])),
                float(1.0 / (1.0 + np.exp(-th[3]))), float(th[4]))

    def fit_smooth(th0, lift, fall, wt, which, iters):
        th, _ = _simplex_min(lambda th: total_loss(unpack(th), lift, fall, wt, which), th0,
                             [0.05, 0.05, 0.05, 0.1, 0.03], iters=iters)
        return th

    th = [np.log(max(per0, 1e-3)), crowd0, np.log(throw0), np.log(keep0 / (1.0 - keep0)), base0]
    wt = (1.0, 1.0)
    th = fit_smooth(th, 0.5 * top, 0.5 * top, wt, shifts[:n_cal], 160)
    smooth = unpack(th)

    # size of the reading noise on each meter (it grows with the reading), from what the fit leaves over
    res = [[], []]
    lev = [[], []]
    for U, Y in shifts[:n_cal]:
        a, o = states_for(U, 0.5 * top, 0.5 * top)
        p0, _ = _best_pile(smooth, a, o, U, Y, wt)
        term, stale = _relay_model(smooth, a, o, U, np.array([p0]))
        res[0] += list(term[:, 0] - Y[:, 0])
        res[1] += list(stale[:, 0] - Y[:, 1])
        lev[0] += list(term[:, 0])
        lev[1] += list(stale[:, 0])
    noise = []
    for j in range(2):
        r = np.abs(np.asarray(res[j])) * np.sqrt(np.pi / 2.0)
        X = np.column_stack([np.ones(len(r)), np.abs(np.asarray(lev[j]))])
        c, *_ = np.linalg.lstsq(X, r, rcond=None)
        floor = 0.25 * float(np.sqrt(np.mean(np.square(res[j])))) + 1e-3
        noise.append((max(float(c[0]), floor), max(float(c[1]), 0.0)))
    wt = (1.0 / float(np.mean(np.square(res[0]))), 1.0 / float(np.mean(np.square(res[1]))))

    # --- stage 2: close in on the two switching rates by halving, reading the loop state off the model
    per_hand, crowding, throw, keep, base = smooth
    lift_lo, lift_hi = lo[0], top          # the loop cuts in somewhere in here
    fall_lo, fall_hi = lo[0], top          # and drops out somewhere in here
    probe_shut = hi[2]
    hand_choices = np.linspace(lo[1], hi[1], 7)

    def one_turn(pile, arriving, loop_on, hands):
        room = per_hand * hands ** crowding
        side = throw * probe_shut * arriving if loop_on else 0.0
        desk = pile + arriving - side
        sent = min(desk, room)
        return sent + keep * side, base + (desk - sent) / room, desk - sent

    def apart(pile, arriving, hands):
        """How far apart, in noise units, the two loop states would read at this turn."""
        t1, s1, _ = one_turn(pile, arriving, True, hands)
        t0, s0, _ = one_turn(pile, arriving, False, hands)
        nt = noise[0][0] + noise[0][1] * 0.5 * (abs(t1) + abs(t0))
        ns = noise[1][0] + noise[1][1] * 0.5 * (abs(s1) + abs(s0))
        return (t1, s1), (t0, s0), nt, ns, ((t1 - t0) / nt) ** 2 + ((s1 - s0) / ns) ** 2

    cycle = ["lift", "top", "fall"] + ["rest"] * max(1, road - 2)
    for _ in range(4):
        lab.reset()
        feeds, kinds, seqU, seqY = [], [], [], []
        pile = 0.0
        ev = {"lift": 0.0, "fall": 0.0}
        tries = {"lift": 0, "fall": 0}
        for t in range(T):
            kind = "rest" if t == 0 else cycle[(t - 1) % len(cycle)]
            if kind in ("lift", "fall") and t + road >= T:
                kind = "rest"                                  # its answer would come after the shift
            if kind == "lift":
                x = 0.5 * (lift_lo + lift_hi)
            elif kind == "fall":
                x = 0.5 * (fall_lo + fall_hi)
            else:
                x = top if kind == "top" else 0.0
            feeds.append(x)
            kinds.append(kind)
            akind, a = (kinds[t - road], feeds[t - road]) if (t >= road and t > 0) else ("rest", 0.0)
            hands = hi[1]
            if akind in ("lift", "fall"):                      # pick the desk strength that tells the two apart best
                hands = max(hand_choices, key=lambda h: apart(pile, a, h)[4])
            u = [x, float(hands), probe_shut]
            y = lab.step(u)
            seqU.append(u)
            seqY.append(y)
            if t == 0:                                         # nothing can have arrived yet
                pile = max(y[1] - base, 0.0) * per_hand * hands ** crowding
                continue
            if akind in ("lift", "fall"):
                on_r, off_r, nt, ns, _ = apart(pile, a, hands)
                gain = (((y[0] - off_r[0]) ** 2 - (y[0] - on_r[0]) ** 2) / nt ** 2
                        + ((y[1] - off_r[1]) ** 2 - (y[1] - on_r[1]) ** 2) / ns ** 2)
                ev[akind] += gain
                tries[akind] += 1
                if abs(ev[akind]) > 30.0 or tries[akind] >= 4:
                    if akind == "lift":
                        if ev[akind] > 0:
                            lift_hi = a
                        else:
                            lift_lo = a
                    else:
                        if ev[akind] > 0:
                            fall_hi = a                        # still in at this rate: it drops out lower
                        else:
                            fall_lo = a
                    ev[akind], tries[akind] = 0.0, 0
                pile = one_turn(pile, a, gain > 0, hands)[2]
            else:
                pile = one_turn(pile, a, akind == "top", hands)[2]
        shifts.append((np.asarray(seqU, float), np.asarray(seqY, float)))
    lift = 0.5 * (lift_lo + lift_hi)
    fall = 0.5 * (fall_lo + fall_hi)

    # --- stage 3: two freely varied shifts, then polish the smooth numbers on everything
    for _ in range(2):
        run(np.column_stack([blocks(lo[0], hi[0]), blocks(lo[1], hi[1]), blocks(lo[2], hi[2])]))
    th = fit_smooth(th, lift, fall, wt, shifts, 120)
    smooth = unpack(th)

    def predict(hist_u, hist_y, future_u):
        hu = np.asarray(hist_u, float)
        hy = np.asarray(hist_y, float)
        fu = np.asarray(future_u, float)
        U = np.vstack([hu, fu])
        a, o = _loop_states(U, road, lift, fall)
        p0, _ = _best_pile(smooth, a, o, U, hy, wt)
        term, stale = _relay_model(smooth, a, o, U, np.array([p0]))
        return np.column_stack([term[len(hu):, 0], stale[len(hu):, 0]])

    return predict
