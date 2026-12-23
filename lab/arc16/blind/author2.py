import numpy as np

LAWS = [
    ("von_mises_stress", lambda x1, x2, x3, a: np.sqrt(0.5 * ((x1 - x2)**2 + (x2 - x3)**2 + (x3 - x1)**2)), None),
    ("anelastic_relaxation_peak", lambda x1, x2, x3, a: 2.0 * x1 * np.exp(a / x2 - a) / (1.0 + (x1 * np.exp(a / x2 - a))**2), 1.8),
    ("weibull_failure_probability", lambda x1, x2, x3, a: 1.0 - np.exp(-x3 * (x1 / 2.0)**a), (5.0, 10.0)),
    ("frenkel_lattice_shear", lambda x1, x2, x3, a: x2 * np.sin(2.0 * np.pi * x3 / a), 1.1),
]
