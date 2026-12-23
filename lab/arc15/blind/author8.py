import numpy as np

LAWS = [
    ("arrhenius_rate", lambda x1, x2, x3, a: np.exp(-4.0 / x1), None),
    ("beer_lambert", lambda x1, x2, x3, a: np.exp(-a * x2 * x3), (0.2, 0.8)),
    ("photon_number_spectrum", lambda x1, x2, x3, a: x1 ** 2 / (np.exp(x1 / x2) - 1.0), None),
    ("laminar_turbulent_friction", lambda x1, x2, x3, a: np.where(1.0 + x1 * x2 < a, 1.0 / (1.0 + x1 * x2), a ** -0.75 * (1.0 + x1 * x2) ** -0.25), 4.0),
]
