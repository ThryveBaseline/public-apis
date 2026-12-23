import numpy as np

LAWS = [
    ("nernst_log_ratio", lambda x1, x2, x3, a: x3 * np.log(x1 / x2), None),
    ("hill_saturation", lambda x1, x2, x3, a: x2**a / (x3**a + x2**a), 3.0),
    ("driven_resonance", lambda x1, x2, x3, a: (x1 * x2)**2 / ((a**2 - x2**2)**2 + (x1 * x2)**2), (1.0, 2.5)),
    ("hoop_bifurcation", lambda x1, x2, x3, a: x1 * np.sqrt(np.maximum(1.0 - (a / (x3**2 * x1))**2, 0.0)), 2.5),
]
