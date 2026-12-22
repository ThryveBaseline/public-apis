import numpy as np

WORLDS = [
    ("leaky_bucket", lambda x, y, u, a, c: np.where(x + u < 3, 0, np.where(x + u > 9, 6, x + u - 3)) % 7),
    ("cyclic_dominance", lambda x, y, u, a, c: np.where((x - u) % 7 < 4, x, u) % 7),
    ("keep_heading", lambda x, y, u, a, c: np.where(x >= y, x + u, x - u) % 7),
    ("fano_third_point", lambda x, y, u, a, c: (4 * (x + u) - a ** 3 * (x - u) ** 4) % 7),
]
