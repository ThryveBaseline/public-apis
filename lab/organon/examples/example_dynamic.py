"""Example world, with episodes. It shows memory and a hidden draw at reset.

Do not copy its mechanism into a submitted world.
"""
import numpy as np


class World:
    def __init__(self, seed, variant=0):
        self.rng = np.random.default_rng(seed)
        v = np.random.default_rng(2000 + variant)
        self.g = 1.5 * (v.uniform(0.7, 1.3) if variant else 1.0)
        self.echo = 0.5 * (v.uniform(0.7, 1.3) if variant else 1.0)
        self.offset = 0.0
        self.prev = 0.0

    def manual(self):
        return {
            "name": "Example echo line",
            "story": "One valve and one meter. Each run starts from a slightly different resting level.",
            "claims": [],
            "controls": [{"name": "p", "lo": 0.0, "hi": 1.0, "deploy_lo": 0.0, "deploy_hi": 1.5}],
            "observables": ["z"],
            "horizon": 12,
            "budget": 240,
            "n_log_episodes": 0,
            "objective": None,
        }

    def reset(self):
        self.offset = self.rng.normal(0.0, 0.3)          # hidden, drawn once per episode
        self.prev = 0.0

    def step(self, u, clean=False):
        p = u[0]
        z = self.g * (p + self.echo * self.prev) + self.offset
        self.prev = p
        noise = self.rng.normal(0.0, 0.02)
        return [z] if clean else [z + noise]

    def logs(self):
        return []

    def truth(self):
        return {
            "edges": {"p": {"z": True}},
            "memory": True,
            "hidden_variation": True,
            "logs_confounded": False,
            "regime_switch": False,
            "false_claims": [],
            "description": "z_t = g (p_t + echo p_{t-1}) + offset, offset drawn at reset.",
        }


def reference_solver(lab):
    rng = np.random.default_rng(0)
    T = lab.manual()["horizon"]
    rows, ys, ep = [], [], []
    for e in range(15):
        lab.reset()
        prev = 0.0
        for t in range(T):
            p = float(rng.uniform(0, 1)) if t % 3 == 0 else p
            ys.append(lab.step([p])[0])
            rows.append([p, prev])
            ep.append(e)
            prev = p
    X = np.column_stack([np.asarray(rows), np.eye(15)[ep]])
    coef, *_ = np.linalg.lstsq(X, np.asarray(ys), rcond=None)
    g1, g2 = coef[0], coef[1]

    def predict(hist_u, hist_y, future_u):
        hu = np.asarray(hist_u, float)[:, 0]
        prev = np.concatenate([[0.0], hu[:-1]])
        offset = float(np.mean(np.asarray(hist_y, float)[:, 0] - g1 * hu - g2 * prev))
        fu = np.asarray(future_u, float)[:, 0]
        fprev = np.concatenate([hu[-1:], fu[:-1]])
        return (g1 * fu + g2 * fprev + offset)[:, None]
    return predict
