import numpy as np

WORLDS = [
    ("threshold_counter", lambda x, y, u, a, c: np.where(u >= c, x + a, x) % 7),
    ("continued_fraction", lambda x, y, u, a, c: (u + a * x ** 5) % 7),
    ("euclid_remainder", lambda x, y, u, a, c: (y % (x + 1) + u) % 7),
    ("nim_sum", lambda x, y, u, a, c: ((x + u) % 2 + 2 * ((x // 2 + u // 2) % 2) + 4 * ((x // 4 + u // 4) % 2)) % 7),
]
