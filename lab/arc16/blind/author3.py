import numpy as np

LAWS = [
    ("plume_ground_conc", lambda x1, x2, x3, a: np.exp(-0.5 * (x1 / x2) ** 2) / x2, None),
    ("diurnal_soil_wave", lambda x1, x2, x3, a: np.exp(-x1 / x3) * np.sin(a * x2 - x1 / x3), 6.283185307179586),
    ("soil_moisture_et_ramp", lambda x1, x2, x3, a: x2 * np.minimum(np.maximum((x1 - a) / x3, 0.0), 1.0), (0.5, 1.5)),
    ("damped_resonance_gain", lambda x1, x2, x3, a: 1.0 / np.sqrt((1.0 - (x1 / x2) ** 2) ** 2 + (2.0 * a * x1 / x2) ** 2), (0.2, 0.6)),
]
