import numpy as np

WORLDS = [
    ("quadratic_input", lambda x, y, u, a, c: (x + a * u * u) % 7),
    ("reset_on_match", lambda x, y, u, a, c: np.where(u == x, a, x + y) % 7),
    ("cube_drive", lambda x, y, u, a, c: (x ** 3 + c * u) % 7),
    ("base7_shift", lambda x, y, u, a, c: ((7 * y + x + u) // c) % 7),
]
