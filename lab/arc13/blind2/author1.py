import numpy as np

WORLDS = [
    ("threshold_gate", lambda x, y, u, a, c: np.where(u >= c, x + a, x) % 7),
    ("lagged_product", lambda x, y, u, a, c: (x * y + u) % 7),
    ("exp_of_state", lambda x, y, u, a, c: (a * 3 ** x + u) % 7),
    ("nim_sum", lambda x, y, u, a, c: ((x + u) % 2 + 2 * ((x // 2 + u // 2) % 2) + 4 * ((x // 4 + u // 4) % 2)) % 7),
]
