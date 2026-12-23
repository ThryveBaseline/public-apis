import numpy as np

LAWS = [
    ("mm1_queue_content", lambda x1, x2, x3, a: x2 / x3, None),
    ("fixed_charge_notch", lambda x1, x2, x3, a: np.where(x3 >= a, x1, 0.0), 1.7),
    ("logit_share", lambda x1, x2, x3, a: 1.0 / (1.0 + np.exp(a * (x1 - x2))), (2.0, 4.5)),
    ("cyclic_offered_load", lambda x1, x2, x3, a: x3 * (x2 * np.sin(a * x1) - a * np.cos(a * x1)) / (x2 ** 2 + a ** 2), 3.3),
]
