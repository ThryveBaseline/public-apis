import numpy as np
LAWS = [
    ("toy_curve", lambda x1, x2, x3, a: x2 * np.tanh(3.0 * (x1 - 1.7)), None),
    ("toy_product", lambda x1, x2, x3, a: np.exp(-x1) * np.sin(2.0 * x2 / x3), None),
    ("toy_shift", lambda x1, x2, x3, a: x3 * np.sqrt(np.maximum(x2 - a, 0.0)), (1.0, 2.0)),
    ("toy_rank2", lambda x1, x2, x3, a: np.cos(2.0 * (x1 - a)), (0.0, 1.5)),
    ("toy_ratio", lambda x1, x2, x3, a: 1.0 / (1.0 + np.exp((x1 - x2) / (0.3 * x3))), None),
    ("toy_product_smooth", lambda x1, x2, x3, a: np.exp(-x1) * np.tanh(1.5 * (x2 - x3)), None),
]
