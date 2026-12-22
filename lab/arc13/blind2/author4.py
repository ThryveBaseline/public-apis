import numpy as np

WORLDS = [
    ("threshold_tick", lambda x, y, u, a, c: np.where(u >= c, x + a, x)),
    ("continued_fraction", lambda x, y, u, a, c: a * ((x ** 2 % 7) ** 2 % 7 * x % 7) + u),
    ("nim_sum", lambda x, y, u, a, c: (x + u) % 2 + 2 * ((x // 2 + u // 2) % 2) + 4 * ((x // 4 + u // 4) % 2)),
    ("speed_plus_input", lambda x, y, u, a, c: np.where(x >= y, x - y, y - x) + u),
]
