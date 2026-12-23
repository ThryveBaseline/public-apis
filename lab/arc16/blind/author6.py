import numpy as np

LAWS = [
    ("arrhenius_rate", lambda x1, x2, x3, a: x1 * np.exp(-x2 / x3), None),
    ("photo_threshold", lambda x1, x2, x3, a: x2 * np.maximum(x1 - a, 0.0), 1.4),
    ("resonant_absorption", lambda x1, x2, x3, a: (x2 * x1) ** 2 / ((a ** 2 - x1 ** 2) ** 2 + (x2 * x1) ** 2), (1.0, 2.5)),
    ("quantum_oscillation", lambda x1, x2, x3, a: (x2 * x3 / x1) / np.sinh(x2 * x3 / x1) * np.cos(2.0 * np.pi * a / x1), 1.2),
]
