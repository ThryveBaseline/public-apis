import numpy as np

LAWS = [
    ("rectified_carrier", lambda x1, x2, x3, a: np.abs(np.sin(a * x1)), 3.0),
    ("contrast_coincidence", lambda x1, x2, x3, a: np.tanh(4.0 * (x1 - 1.5)) * np.tanh(4.0 * (x2 - 1.5)), None),
    ("opening_flow", lambda x1, x2, x3, a: x2 * np.sqrt(np.maximum(x1 - a, 0.0)), (1.0, 2.0)),
    ("switched_gain", lambda x1, x2, x3, a: np.where(x1 > x2, x3, 1.0 / x3), None),
]
