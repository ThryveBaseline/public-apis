import numpy as np

WORLDS = [
    ("hysteresis_latch", lambda x, y, u, a, c: np.where(u >= 5, 6, np.where(u <= 1, 0, x)) % 7),
    ("gap_orientation", lambda x, y, u, a, c: ((x - y) * (y - u) * (u - x)) % 7),
    ("trit_transpose", lambda x, y, u, a, c: (3 * (x % 3) + x // 3 + u) % 7),
    ("avoid_previous", lambda x, y, u, a, c: np.where((x + u) % 7 == y, (x + u + 1) % 7, (x + u) % 7)),
]
