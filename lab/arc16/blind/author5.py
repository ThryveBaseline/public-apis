import numpy as np

LAWS = [
    ("herd_immunity_threshold", lambda x1, x2, x3, a: np.maximum(0.0, 1.0 - x2 / x1), None),
    ("forced_cycle_resonance", lambda x1, x2, x3, a: 1.0 / np.sqrt((1.0 - x3**2 / (x1 * x2))**2 + a**2 * x3**2 / (x1 * x2)), 0.6),
    ("seasonal_transmission", lambda x1, x2, x3, a: x1 * np.cos(6.283185307179586 * (x3 - a)), (0.0, 1.0)),
    ("ricker_two_generations", lambda x1, x2, x3, a: x1 * np.exp(a * (1.0 - x1 / x2)) * np.exp(a * (1.0 - x1 * np.exp(a * (1.0 - x1 / x2)) / x2)), 2.5),
]
