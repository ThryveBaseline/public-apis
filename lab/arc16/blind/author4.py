import numpy as np

LAWS = [
    ("fresnel_reflectance", lambda x1, x2, x3, a: ((x1 - x2) / (x1 + x2)) ** 2, None),
    ("direct_gap_absorptance", lambda x1, x2, x3, a: 1.0 - np.exp(-x3 * np.sqrt(np.maximum(x2 - a, 0.0))), 1.42),
    ("etalon_airy_transmission", lambda x1, x2, x3, a: 1.0 / (1.0 + a * np.sin(x1 * x2 / x3) ** 2), (1.0, 8.0)),
    ("fermi_dirac_occupancy", lambda x1, x2, x3, a: 1.0 / (1.0 + np.exp((x1 - x2) / (a * x3))), 0.2),
]
