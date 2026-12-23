import numpy as np

LAWS = [
    ("overflow_loss", lambda x1, x2, x3, a: np.maximum(x1 - x2, 0.0), None),
    ("detuning_resonance", lambda x1, x2, x3, a: 1.0 / (1.0 + ((x1 - x2) / a) ** 2), 0.2),
    ("activated_throughput", lambda x1, x2, x3, a: x1 / (1.0 + np.exp(-(x2 - a) / 0.15)), (1.0, 2.5)),
    ("path_interference", lambda x1, x2, x3, a: np.sin(3.0 * x1 * x2 / x3) / (1.0 + x3), None),
]
