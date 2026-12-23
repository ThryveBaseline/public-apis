import numpy as np

LAWS = [
    ("first_order_elimination", lambda x1, x2, x3, a: np.exp(-x2 * x3), None),
    ("hemoglobin_oxygen_content", lambda x1, x2, x3, a: x3 * x1 ** a / (x1 ** a + x2 ** a), 2.7),
    ("renal_tm_spillover", lambda x1, x2, x3, a: np.maximum(x1 * x2 - a, 0.0), (1.0, 2.5)),
    ("tuned_resonance_gain", lambda x1, x2, x3, a: 1.0 / np.sqrt((1.0 - (x1 / a) ** 2) ** 2 + (x1 / (a * x3)) ** 2), (1.0, 2.2)),
]
