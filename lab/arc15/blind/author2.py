import numpy as np

LAWS = [
    ("newton_cooling", lambda x1, x2, x3, a: x3 * np.exp(-x1 / x2), None),
    ("rocket_delta_v", lambda x1, x2, x3, a: x1 * np.log(1.0 + x2 / x3), None),
    ("driven_resonance", lambda x1, x2, x3, a: 1.0 / np.sqrt((a**2 - x3**2)**2 + (x1 * x3)**2), (1.2, 2.4)),
    ("convection_onset", lambda x1, x2, x3, a: x1 * np.maximum(1.0 - a / (x1 * x2**3), 0.0), 1.708),
]
