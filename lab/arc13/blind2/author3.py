import numpy as np

WORLDS = [
    ("abs_gap", lambda x, y, u, a, c: np.where(x >= u, x - u, u - x)),
    ("quad_drive", lambda x, y, u, a, c: (x * x + a * u) % 7),
    ("recall_gate", lambda x, y, u, a, c: np.where(u < c, y, x + u) % 7),
    ("power_shift", lambda x, y, u, a, c: (x ** u + a) % 7),
]
