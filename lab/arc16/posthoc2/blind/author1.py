import numpy as np

LAWS = [
    ("michaelis_menten", lambda x1, x2, x3, a: x1 / (a + x1), 0.8),
    ("debye_loss_peak", lambda x1, x2, x3, a: a * x1 / (1.0 + (a * x1) ** 2), (0.3, 2.0)),
    ("gaussian_beam_spot", lambda x1, x2, x3, a: np.exp(-((x1 - 1.75) ** 2 + (x2 - 1.75) ** 2) / 0.3), None),
    ("damped_standing_wave", lambda x1, x2, x3, a: np.cos(a * x1) * np.exp(-x3 / 1.5), 2.5),
]
