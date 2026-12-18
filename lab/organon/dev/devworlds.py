"""Development worlds written by the engine's author. Known mechanisms; never used for confirmation."""
import numpy as np


def _man(name, controls, obs, T, budget, nlog=0, objective=None, claims=()):
    return {"name": name, "story": "development world", "claims": list(claims),
            "controls": [{"name": n, "lo": lo, "hi": hi, "deploy_lo": dlo, "deploy_hi": dhi}
                         for n, lo, hi, dlo, dhi in controls],
            "observables": list(obs), "horizon": T, "budget": budget, "n_log_episodes": nlog,
            "objective": objective}


class Base:
    T = 1
    def __init__(self, seed, variant=0):
        self.rng = np.random.default_rng(seed)
        v = np.random.default_rng(500 + variant)
        self.f = v.uniform(0.75, 1.25, 8) if variant else np.ones(8)
        self._logs = None
    def reset(self):
        pass
    def logs(self):
        return []


class Dev1(Base):
    """static: saturation x power; inert control; sound logs"""
    def manual(self):
        return _man("dev1", [("a", 0, 2, 0, 2.6), ("b", 0.5, 3, 0.5, 3), ("c", 0, 1, 0, 1)], ["y1", "y2"], 1, 90, 30,
                    {"weights": {"y1": 1.0}, "at": "final", "limits": {"y2": 1.6}})
    def step(self, u, clean=False):
        a, b, c = u
        y1 = 3 * self.f[0] * a / (0.4 * self.f[1] + a) * b ** 1.5
        y2 = np.exp(-1.2 * self.f[2] * c) * (1 + 0.5 * a)
        n = self.rng.normal(0, 1, 2) * [0.15, 0.02]
        return [y1, y2] if clean else [y1 + n[0], y2 + n[1]]
    def logs(self):
        if self._logs is None:
            r = np.random.default_rng(3); self._logs = []
            for _ in range(30):
                u = [r.uniform(0, 2), r.uniform(0.5, 3), r.uniform(0, 1)]
                self._logs.append({"u": [u], "y": [self.step(u)]})
        return self._logs
    def truth(self):
        return {"edges": {"a": {"y1": True, "y2": True}, "b": {"y1": True, "y2": False}, "c": {"y1": False, "y2": True}},
                "memory": False, "hidden_variation": False, "logs_confounded": False, "regime_switch": False,
                "false_claims": [], "description": "y1=3a/(0.4+a) b^1.5; y2=exp(-1.2c)(1+0.5a)"}


class Dev2(Base):
    """static: hidden factor shared by two gauges, a threshold, confounded logs"""
    def manual(self):
        return _man("dev2", [("x", 0, 1, 0, 1.4), ("w", 0, 2, 0, 2)], ["y1", "y2"], 1, 110, 40)
    def reset(self):
        self.h = self.rng.normal(0, 1)
    def step(self, u, clean=False):
        x, w = u
        y1 = 2 * self.f[0] * x * w / (1 + w) + 0.25 * self.h
        y2 = 1.5 * self.f[1] * max(x - 0.5, 0) + 0.15 * self.h
        n = self.rng.normal(0, 0.02, 2)
        return [y1, y2] if clean else [y1 + n[0], y2 + n[1]]
    def logs(self):
        if self._logs is None:
            r = np.random.default_rng(4); self._logs = []
            for _ in range(40):
                self.reset()
                x = float(np.clip(0.5 + 0.3 * self.h + r.normal(0, 0.05), 0, 1))
                u = [x, r.uniform(0, 2)]
                self._logs.append({"u": [u], "y": [self.step(u)]})
        return self._logs
    def truth(self):
        return {"edges": {"x": {"y1": True, "y2": True}, "w": {"y1": True, "y2": False}},
                "memory": False, "hidden_variation": True, "logs_confounded": True, "regime_switch": True,
                "false_claims": [], "description": "hidden h moves both gauges and the logged x"}


class Dev3(Base):
    """episodes: a relaxing hidden state; sound logs"""
    def manual(self):
        return _man("dev3", [("q", 0, 1, 0, 1.4), ("r", 0, 1, 0, 1)], ["y1", "y2"], 20, 500, 10)
    def reset(self):
        self.x = 0.0
    def step(self, u, clean=False):
        q, r = u
        self.x += 0.3 * self.f[0] * (q - self.x)
        y1 = 2 * self.x + 0.5 * self.f[1] * r
        y2 = self.x ** 2
        n = self.rng.normal(0, 0.02, 2)
        return [y1, y2] if clean else [y1 + n[0], y2 + n[1]]
    def logs(self):
        if self._logs is None:
            r = np.random.default_rng(5); self._logs = []
            for _ in range(10):
                self.reset(); us, ys = [], []
                for t in range(20):
                    if t % 4 == 0:
                        u = [r.uniform(0, 1), r.uniform(0, 1)]
                    us.append(list(u)); ys.append(self.step(u))
                self._logs.append({"u": us, "y": ys})
        return self._logs
    def truth(self):
        return {"edges": {"q": {"y1": True, "y2": True}, "r": {"y1": True, "y2": False}},
                "memory": True, "hidden_variation": False, "logs_confounded": False, "regime_switch": False,
                "false_claims": [], "description": "x relaxes to q at rate 0.3"}


class Dev4(Base):
    """episodes: a gain drawn per episode, a threshold, a one-step echo"""
    def manual(self):
        return _man("dev4", [("u", 0, 2, 0, 2.6)], ["y"], 16, 400)
    def reset(self):
        self.g = self.rng.uniform(0.6, 1.4); self.prev = 0.0
    def step(self, u, clean=False):
        y = self.g * (1.5 * self.f[0] * max(u[0] - 0.8, 0) + 0.3 * self.prev + 0.4)
        self.prev = u[0]
        n = self.rng.normal(0, 0.02)
        return [y] if clean else [y + n]
    def truth(self):
        return {"edges": {"u": {"y": True}}, "memory": True, "hidden_variation": True, "logs_confounded": False,
                "regime_switch": True, "false_claims": [], "description": "per-episode gain times threshold law"}


class Dev5(Base):
    """episodes: growth whose rate depends on the state itself and on the control; random start"""
    def manual(self):
        return _man("dev5", [("u", 0, 1, 0, 1.3)], ["y"], 24, 600)
    def reset(self):
        self.x = self.rng.uniform(0.1, 0.3)
    def step(self, u, clean=False):
        self.x += 0.5 * self.f[0] * u[0] * self.x * (1 - self.x / 1.0) - 0.05 * self.x
        n = self.rng.normal(0, 0.01)
        return [self.x] if clean else [self.x + n]
    def truth(self):
        return {"edges": {"u": {"y": True}}, "memory": True, "hidden_variation": True, "logs_confounded": False,
                "regime_switch": False, "false_claims": [], "description": "logistic growth with controlled rate"}


class Dev6(Base):
    """episodes: a two-threshold relay and a four-step delay. Outside what the engine can build."""
    def manual(self):
        return _man("dev6", [("v", 0, 1, 0, 1.2)], ["y"], 20, 500)
    def reset(self):
        self.s = 0.0; self.buf = [0.0] * 4
    def step(self, u, clean=False):
        v = u[0]
        if v > 0.7: self.s = 1.0
        elif v < 0.3: self.s = 0.0
        y = 2 * self.s + 0.8 * self.buf[0]
        self.buf = self.buf[1:] + [v]
        n = self.rng.normal(0, 0.02)
        return [y] if clean else [y + n]
    def truth(self):
        return {"edges": {"v": {"y": True}}, "memory": True, "hidden_variation": False, "logs_confounded": False,
                "regime_switch": True, "false_claims": [], "description": "relay with hysteresis plus a 4-step delay"}


WORLDS = {"dev1": Dev1, "dev2": Dev2, "dev3": Dev3, "dev4": Dev4, "dev5": Dev5, "dev6": Dev6}
