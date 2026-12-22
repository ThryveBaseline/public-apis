import numpy as np

WORLDS = [
    ("inertia", lambda x, y, u, a, c: (2 * x + 6 * y + u) % 7),
    ("gain_reset", lambda x, y, u, a, c: (x * (u + a) + c) % 7),
    ("pursuit", lambda x, y, u, a, c: np.where(u > x, x + 1, np.where(u < x, x + 6, x)) % 7),
    ("wrap_toll", lambda x, y, u, a, c: ((x + u) % 7 + a * ((x + u) // 7)) % 7),
]
