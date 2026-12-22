import numpy as np

WORLDS = [
    ("clamped_tank", lambda x, y, u, a, c: np.where(x + u < 3, 0, np.where(x + u > 9, 6, x + u - 3))),
    ("paley_duel", lambda x, y, u, a, c: np.where(((u + 7 - x) ** 3) % 7 == 1, u, x)),
    ("trend_stride", lambda x, y, u, a, c: np.where(x >= y, x + u, x + 7 - u)),
    ("crossed_wires", lambda x, y, u, a, c: np.where(x == 0, a, np.where(x == a, 0, x)) + u),
]
