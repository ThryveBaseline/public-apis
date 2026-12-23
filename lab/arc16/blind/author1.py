import numpy as np

LAWS = [
    ("malus_polariser", lambda x1, x2, x3, a: x1 * np.cos(x2)**2, None),
    ("planck_radiance", lambda x1, x2, x3, a: x2**3 / (np.exp(a * x2 / x3) - 1.0), 1.4388),
    ("microlens_magnification", lambda x1, x2, x3, a: (a**2 + ((x1 - x2) / x3)**2 + 2.0) / np.sqrt((a**2 + ((x1 - x2) / x3)**2) * (a**2 + ((x1 - x2) / x3)**2 + 4.0)), (0.3, 1.2)),
    ("lyman_edge_depth", lambda x1, x2, x3, a: x3 * np.where(x1 >= a, (a / x1)**3, 0.0), 1.36),
]
