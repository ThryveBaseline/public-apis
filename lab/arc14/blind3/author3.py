import numpy as np

WORLDS = [
    ("clipped_tank", lambda x, y, u, a, c: np.where(x + u < 3, 0, np.where(x + u > 9, 6, x + u - 3))),
    ("three_term_potential", lambda x, y, u, a, c: ((a + 7 - u) * x + (7 - y) + c) % 7),
    ("direction_memory", lambda x, y, u, a, c: np.where(x >= y, x + u, x + 7 - u) % 7),
    ("paley_challenger", lambda x, y, u, a, c: np.where(((u + 7 - x) ** 3) % 7 == 1, u, x)),
]
