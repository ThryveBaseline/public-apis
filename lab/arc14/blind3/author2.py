import numpy as np

WORLDS = [
    ("saturating_tank", lambda x, y, u, a, c: np.where(x + u < 3, 0, np.where(x + u > 9, 6, x + u - 3))),
    ("cyclic_dominance", lambda x, y, u, a, c: np.where((u + 6 - x) % 7 < 3, u, x)),
    ("no_backtrack_walk", lambda x, y, u, a, c: np.where((x + u) % 7 == y, x, x + u)),
    ("bit_polynomial", lambda x, y, u, a, c: (x // 4) * u**2 + ((x // 2) % 2) * u + x % 2 + a),
]
