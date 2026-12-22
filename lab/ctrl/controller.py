"""Evidence-driven configuration controller. Standard library only.

One system, several configurations of it (for example: plain, internal loop, external tool, both). The controller
says how far to trust each configuration for the next item, from what earlier items revealed.

Contract
  1. Feedback timing. A decision uses only feedback reported before it. Every call is appended to a ledger, and
     replay() of any ledger prefix reproduces every decision in that prefix.
  2. Announced states. The caller passes what the system announces about itself at decision time (for example a
     tool's own state: nothing contradicted, contradicted, grown). Records are kept per state.
  3. Versions. A change of a configuration's implementation is declared by the caller, never inferred. The policy
     is "carry" (keep the record), "restart" (start a new one) or "hedge" (keep both; evidence chooses). Nothing
     is deleted: the ledger keeps the old record and the declaration that ended it.
  4. Comparisons, not accounts. No call clears one configuration's losses while the others keep theirs.
  5. Cost. Calls can carry seconds; totals are kept per configuration.

Mixture    Every configuration answered the item, and each reports the log-probability it gave the revealed
           outcome. Weights are an exact Bayesian mixture within each segment of an episode. The starting weights
           are equal, or (memory=True) learned across episodes for each state a segment can start in.
Hedged     Two Mixture controllers across a declared change: one carries its memory, one restarts it.
Selection  One configuration answers, or none does. The outcome is success or failure. A Beta record per state
           and configuration; the choice is by posterior mean or by Thompson sampling from a seeded generator;
           where no configuration can plausibly reach a floor, the controller abstains."""
import math
import random

LN2 = math.log(2.0)


def _norm(lw):
    m = max(lw)
    w = [math.exp(v - m) for v in lw]
    s = sum(w)
    return [v / s for v in w]


def _lse(lw):
    m = max(lw)
    return m + math.log(sum(math.exp(v - m) for v in lw))


class Mixture:
    """An episode is cut into segments by announced structural changes. Inside a segment the weights are an exact
    Bayesian mixture: prior times the probability each configuration gave to what was revealed in the segment.
    The prior is equal, or (memory=True) learned: for each announced state a segment can start in, the smoothed
    sum of the closing posteriors of earlier segments that started in that state. On a segment's revealed
    outcomes the mixture loses at most ln(1 / prior of the best configuration) more than that configuration."""

    def __init__(self, configs, memory=False, alpha=1.0, gamma=1.0):
        self.configs = list(configs); self.C = len(self.configs)
        self.memory, self.alpha, self.gamma = bool(memory), float(alpha), float(gamma)
        self.n = {}                      # state -> counts per configuration
        self.ledger = []
        self.seconds = {c: 0.0 for c in self.configs}
        self._open = False

    # ---- one episode: begin, then weights / reveal per item, then end
    def begin(self):
        self.ledger.append(["begin"]); self._begin()

    def _begin(self):
        assert not self._open
        self._within = [0.0] * self.C; self._seg = False; self._seg_state = None; self._seg_seen = False
        self._pending = []; self._open = True

    def prior(self, state):
        if not self.memory:
            return [1.0 / self.C] * self.C
        n = self.n.get(state, [0.0] * self.C); tot = sum(n) + self.C * self.alpha
        return [(v + self.alpha) / tot for v in n]

    def weights(self, state=0, restart=False):
        """Weights for the next item. restart=True marks an announced structural change: a new segment starts,
        for every configuration, with the prior of `state`. Elsewhere `state` is recorded but not used."""
        self.ledger.append(["weights", state, bool(restart)]); return self._weights(state, restart)

    def _weights(self, state, restart):
        assert self._open
        if restart or not self._seg:
            self._flush(); self._within = [0.0] * self.C
            self._seg = True; self._seg_state = state; self._seg_seen = False
        pr = self.prior(self._seg_state)
        return _norm([math.log(pr[c]) + self._within[c] for c in range(self.C)])

    def reveal(self, logliks, seconds=None):
        """The last item's outcome was revealed. logliks[c] is the log-probability configuration c gave it.
        Call it only for revealed outcomes."""
        logliks = [float(v) for v in logliks]
        self.ledger.append(["reveal", logliks, seconds]); self._reveal(logliks, seconds)

    def _reveal(self, logliks, seconds):
        assert self._open and self._seg and len(logliks) == self.C
        for c in range(self.C):
            self._within[c] += logliks[c]
        self._seg_seen = True
        if seconds:
            for c, s in zip(self.configs, seconds):
                self.seconds[c] += s

    def _flush(self):
        if self._seg and self._seg_seen:
            self._pending.append((self._seg_state, _norm(self._within)))

    def end(self):
        self.ledger.append(["end"]); self._end()

    def _end(self):
        self._flush(); self._seg = False
        if self.gamma < 1.0:
            for v in self.n.values():
                for c in range(self.C):
                    v[c] *= self.gamma
        for state, q in self._pending:
            v = self.n.setdefault(state, [0.0] * self.C)
            for c in range(self.C):
                v[c] += q[c]
        self._pending = []; self._open = False

    # ---- versions
    def declare_change(self, config, version, policy="restart"):
        """Between episodes. "carry": nothing changes. "restart": the memory of every state starts again, for
        every configuration (a comparison is relative). For "hedge" use Hedged."""
        assert policy in ("carry", "restart") and config in self.configs and not self._open
        self.ledger.append(["change", config, version, policy]); self._change(policy)

    def _change(self, policy):
        if policy == "restart":
            self.n = {}

    @classmethod
    def replay(cls, configs, ledger, **kw):
        """Rebuild a controller from a ledger or a prefix of one. Returns it and every weight vector it gave."""
        me = cls(configs, **kw); out = []
        for ev in ledger:
            me.ledger.append(ev); k = ev[0]
            if k == "begin":
                me._begin()
            elif k == "weights":
                out.append(me._weights(ev[1], ev[2]))
            elif k == "reveal":
                me._reveal(ev[1], ev[2])
            elif k == "end":
                me._end()
            elif k == "change":
                me._change(ev[3])
            else:
                raise ValueError(k)
        return me, out


class Hedged:
    """Across a declared change, two Mixture controllers run side by side: one carries its memory, one restarts
    it. Their weight vectors are averaged, each in proportion to the probability it has given to what was
    revealed since the change. On revealed outcomes since the change, the average loses at most ln 2 more than the
    better of the two. A later change keeps the controller the evidence favours and forks again."""

    def __init__(self, configs, **kw):
        self.configs = list(configs); self.kw = kw
        self.ctrls = [Mixture(configs, **kw)]; self.meta = [0.0]; self._last = None
        self.changes = []; self.ledger = []

    def begin(self):
        self.ledger.append(["begin"])
        for c in self.ctrls:
            c.begin()

    def meta_weights(self):
        """Weight on [the controller that carried its memory, the one that restarted it]."""
        return _norm(self.meta)

    def weights(self, state=0, restart=False):
        self.ledger.append(["weights", state, bool(restart)])
        self._last = [c.weights(state, restart) for c in self.ctrls]; m = _norm(self.meta)
        return [sum(m[k] * self._last[k][c] for k in range(len(self.ctrls))) for c in range(len(self.configs))]

    def reveal(self, logliks, seconds=None):
        logliks = [float(v) for v in logliks]
        self.ledger.append(["reveal", logliks, seconds])
        for k, c in enumerate(self.ctrls):
            self.meta[k] += _lse([math.log(max(w, 1e-300)) + v for w, v in zip(self._last[k], logliks)])
            c.reveal(logliks, seconds)

    def end(self):
        self.ledger.append(["end"])
        for c in self.ctrls:
            c.end()

    def declare_change(self, config, version):
        assert config in self.configs
        self.ledger.append(["change", config, version])
        m = _norm(self.meta); keep = self.ctrls[max(range(len(m)), key=m.__getitem__)]
        keep.declare_change(config, version, "carry")
        self.changes.append([config, version, m])
        self.ctrls = [keep, Mixture(self.configs, **self.kw)]; self.meta = [0.0, 0.0]

    @classmethod
    def replay(cls, configs, ledger, **kw):
        me = cls(configs, **kw); out = []
        for ev in ledger:
            k = ev[0]
            if k == "begin":
                me.begin()
            elif k == "weights":
                out.append(me.weights(ev[1], ev[2]))
            elif k == "reveal":
                me.reveal(ev[1], ev[2])
            elif k == "end":
                me.end()
            elif k == "change":
                me.declare_change(ev[1], ev[2])
            else:
                raise ValueError(k)
        return me, out


class Selection:
    def __init__(self, configs, a0=1.0, b0=1.0, thompson=False, seed=0, floor=None, floor_z=2.0, probe=0.0, price=0.0):
        """floor: abstain when no configuration could plausibly reach it in this state, that is, when every
        configuration's expected success plus floor_z standard deviations is below it. An unknown state is
        therefore answered, not refused. probe: probability of answering anyway, so that an abstaining state keeps
        a live record. price: charged per second of a configuration's mean running time."""
        self.configs = list(configs); self.a0, self.b0 = float(a0), float(b0)
        self.thompson, self.seed = bool(thompson), seed
        self.floor, self.floor_z, self.probe, self.price = floor, float(floor_z), float(probe), float(price)
        self.rng = random.Random(seed)
        # Per configuration, the hypotheses about its current version: [log weight, {state: [successes + a0,
        # failures + b0]}]. One hypothesis until a change is declared with policy "hedge".
        self.hyp = {c: [[0.0, {}]] for c in self.configs}
        self.cost = {c: [0.0, 0] for c in self.configs}
        self.version = {c: 0 for c in self.configs}
        self.ledger = []

    def _ab(self, h, state):
        return h[1].setdefault(state, [self.a0, self.b0])

    def version_weights(self, config):
        """Weights of the hypotheses about a configuration's current version, oldest first."""
        return _norm([h[0] for h in self.hyp[config]])

    def mean(self, state, config):
        w = self.version_weights(config)
        return sum(wi * a / (a + b) for wi, (a, b) in zip(w, (self._ab(h, state) for h in self.hyp[config])))

    def upper(self, state, config):
        """Expected success plus floor_z standard deviations of what is known about it."""
        w = self.version_weights(config); m = m2 = 0.0
        for wi, h in zip(w, self.hyp[config]):
            a, b = self._ab(h, state); mu = a / (a + b); var = a * b / ((a + b) ** 2 * (a + b + 1.0))
            m += wi * mu; m2 += wi * (var + mu * mu)
        return m + self.floor_z * math.sqrt(max(m2 - m * m, 0.0))

    def seconds_per_run(self, config):
        s, n = self.cost[config]
        return s / n if n else 0.0

    def decide(self, state=0, exclude=()):
        """Returns the configuration that should answer, or None to abstain. exclude: configurations not to
        consider (for a second attempt after one has run; pass the first run's own signal in `state`)."""
        cands = [c for c in self.configs if c not in exclude]
        best, bv = None, -1e300
        for c in cands:
            if self.thompson:
                hs = self.hyp[c]; w = self.version_weights(c)
                r = self.rng.random(); acc = 0.0; pick = hs[-1]
                for wi, h in zip(w, hs):
                    acc += wi
                    if r <= acc:
                        pick = h; break
                a, b = self._ab(pick, state); v = self.rng.betavariate(a, b)
            else:
                v = self.mean(state, c)
            v -= self.price * self.seconds_per_run(c)
            if v > bv:
                best, bv = c, v
        if self.floor is not None and cands and max(self.upper(state, c) for c in cands) < self.floor:
            if not (self.probe > 0.0 and self.rng.random() < self.probe):
                best = None
        self.ledger.append(["decide", state, best, list(exclude)]); return best

    def report(self, state, config, success=None, seconds=None):
        """success None: the outcome was never revealed; only the cost is recorded."""
        self.ledger.append(["report", state, config, success, seconds])
        if seconds is not None:
            self.cost[config][0] += seconds; self.cost[config][1] += 1
        if success is None:
            return
        hs = self.hyp[config]
        for h in hs:
            ab = self._ab(h, state)
            h[0] += math.log((ab[0] if success else ab[1]) / (ab[0] + ab[1]))     # what this version expected
            ab[0 if success else 1] += 1.0
        if len(hs) > 1:                                                         # drop versions the evidence has ruled out
            w = self.version_weights(config)
            self.hyp[config] = [h for wi, h in zip(w, hs) if wi > 1e-9]

    def declare_change(self, config, version, policy="hedge"):
        """carry: keep the record. restart: a fresh record. hedge: both, as two hypotheses about the new version
        ("it behaves as before", "it is new") at equal odds. The question is one question for the configuration,
        not one per state: outcomes after the change, in any state, decide between them."""
        assert policy in ("carry", "restart", "hedge") and config in self.configs
        self.ledger.append(["change", config, version, policy]); self.version[config] = version
        if policy == "restart":
            self.hyp[config] = [[0.0, {}]]
        elif policy == "hedge":
            w = self.version_weights(config)
            self.hyp[config] = [[math.log(wi) - LN2, h[1]] for wi, h in zip(w, self.hyp[config])] + [[-LN2, {}]]

    @classmethod
    def replay(cls, configs, ledger, **kw):
        """Rebuild from a ledger or a prefix. Returns the controller and its decisions; raises if a replayed
        decision differs from the recorded one."""
        me = cls(configs, **kw); out = []
        for ev in ledger:
            k = ev[0]
            if k == "decide":
                got = me.decide(ev[1], ev[3]); out.append(got)
                if got != ev[2]:
                    raise AssertionError("replay diverged")
            elif k == "report":
                me.report(ev[1], ev[2], ev[3], ev[4])
            elif k == "change":
                me.declare_change(ev[1], ev[2], ev[3])
            else:
                raise ValueError(k)
        return me, out
