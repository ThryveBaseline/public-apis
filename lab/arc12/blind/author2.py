import numpy as np

WORLDS = [
    ("inertia", lambda x, y, u, a, c: (2 * x + 6 * y + u) % 7),
    ("square_drive", lambda x, y, u, a, c: (a * ((x + u) ** 2 % 7) + c) % 7),
    ("wrap_kick", lambda x, y, u, a, c: (x + u + a * ((x + u) // 7)) % 7),
    ("median_drift", lambda x, y, u, a, c: (np.where(x <= y, np.where(y <= u, y, np.where(x <= u, u, x)), np.where(x <= u, x, np.where(y <= u, u, y))) + a) % 7),
]
