import numpy as np

LAWS = [
    ("arrhenius_factor", lambda x1, x2, x3, a: np.exp(-a * x2 / x1), 2.2),
    ("autocatalytic_s_curve", lambda x1, x2, x3, a: 1.0 / (1.0 + a * np.exp(-x1 * x2)), (8.0, 60.0)),
    ("tanks_in_series_pulse", lambda x1, x2, x3, a: 13.5 * (x1 / x3) ** 2 * np.exp(-3.0 * x1 / x3), None),
    ("shrinking_core", lambda x1, x2, x3, a: 1.0 - np.maximum(1.0 - x1 * x3 / (a * x2), 0.0) ** 3, 5.0),
]
