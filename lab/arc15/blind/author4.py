import numpy as np

LAWS = [
    ("shannon_capacity", lambda x1, x2, x3, a: x1 * np.log(1.0 + x2 / x3), None),
    ("rlc_bandpass_gain", lambda x1, x2, x3, a: 1.0 / np.sqrt(1.0 + a**2 * (x1 / x2 - x2 / x1)**2), (0.7, 3.0)),
    ("diode_clipped_divider", lambda x1, x2, x3, a: np.maximum(x1 * x3 / (x2 + x3) - a, 0.0), 0.7),
    ("standing_wave_envelope", lambda x1, x2, x3, a: np.sqrt(1.0 + ((x3 - a) / (x3 + a))**2 + 2.0 * ((x3 - a) / (x3 + a)) * np.cos(2.0 * x1 * x2)), 1.5),
]
