import numpy as np

WORLDS = [
    ("inertia", lambda x, y, u, a, c: (2 * x + u + 7 - y) % 7),
    ("gain_product", lambda x, y, u, a, c: ((a * x) % 7 * u + c) % 7),
    ("chase", lambda x, y, u, a, c: np.where(u > x, x + 1, np.where(u < x, x - 1, x))),
    ("collatz_sum", lambda x, y, u, a, c: np.where((x + u) % 2 == 0, (x + u) // 2, 3 * (x + u) + 1) % 7),
]
