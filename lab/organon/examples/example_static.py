"""Example world, static. It shows the interface. Its mechanism is deliberately dull.

Do not copy its mechanism into a submitted world.
"""
import numpy as np


class World:
    def __init__(self, seed, variant=0):
        self.rng = np.random.default_rng(seed)
        v = np.random.default_rng(1000 + variant)        # numeric parameters depend on the variant only
        scale = v.uniform(0.7, 1.3, 4) if variant else np.ones(4)
        self.k = np.array([2.0, 0.5, 1.0, 0.3]) * scale
        self._logs = None

    def manual(self):
        return {
            "name": "Example static bench",
            "story": "Three dials and two gauges on a test bench. An earlier note says the third "
                     "dial is cosmetic for the first gauge.",
            "claims": ["Dial c does not move gauge y1.", "Gauge y2 falls when dial a is raised."],
            "controls": [
                {"name": "a", "lo": 0.0, "hi": 1.0, "deploy_lo": 0.0, "deploy_hi": 1.3},
                {"name": "b", "lo": 0.0, "hi": 2.0, "deploy_lo": 0.0, "deploy_hi": 2.0},
                {"name": "c", "lo": -1.0, "hi": 1.0, "deploy_lo": -1.0, "deploy_hi": 1.0},
            ],
            "observables": ["y1", "y2"],
            "horizon": 1,
            "budget": 60,
            "n_log_episodes": 20,
            "objective": {"weights": {"y2": 1.0}, "at": "final", "limits": {"y1": 2.2}},
        }

    def reset(self):
        pass                                             # no hidden state in this example

    def step(self, u, clean=False):
        a, b, c = u
        y1 = self.k[0] * a + self.k[1] * b
        y2 = self.k[2] * a * b + self.k[3] * c
        noise = self.rng.normal(0.0, 0.03, 2)            # always draw, whatever the controls
        return [y1, y2] if clean else [y1 + noise[0], y2 + noise[1]]

    def logs(self):
        if self._logs is None:
            r = np.random.default_rng(7)
            self._logs = []
            for _ in range(20):
                u = [r.uniform(0, 1), r.uniform(0, 2), r.uniform(-1, 1)]
                self.reset()
                self._logs.append({"u": [u], "y": [self.step(u)]})
        return self._logs

    def truth(self):
        return {
            "edges": {"a": {"y1": True, "y2": True}, "b": {"y1": True, "y2": True},
                      "c": {"y1": False, "y2": True}},
            "memory": False,
            "hidden_variation": False,
            "logs_confounded": False,
            "regime_switch": False,
            "false_claims": [False, True],
            "description": "y1 = k0 a + k1 b; y2 = k2 a b + k3 c; logs are randomised.",
        }


def reference_solver(lab):
    """Knows the form of the law. Estimates every number from experiments."""
    rng = np.random.default_rng(0)
    U, Y = [], []
    for _ in range(40):
        u = [rng.uniform(0, 1), rng.uniform(0, 2), rng.uniform(-1, 1)]
        lab.reset()
        U.append(u)
        Y.append(lab.step(u))
    U, Y = np.asarray(U), np.asarray(Y)

    def feats(u):
        return np.column_stack([u[:, 0], u[:, 1], u[:, 0] * u[:, 1], u[:, 2]])

    coef, *_ = np.linalg.lstsq(feats(U), Y, rcond=None)

    def predict(hist_u, hist_y, future_u):
        return feats(np.asarray(future_u, float)) @ coef
    return predict
