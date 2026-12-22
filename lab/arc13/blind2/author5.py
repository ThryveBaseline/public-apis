import numpy as np

WORLDS = [
    ("threshold_memory_switch", lambda x, y, u, a, c: np.where(u < a, x + c, y + a) % 7),
    ("state_divided_drive", lambda x, y, u, a, c: ((a * x + c * u) // (y + 1)) % 7),
    ("input_selected_power", lambda x, y, u, a, c: ((x + 1) ** (u % 3 + 1) + c * y + a) % 7),
    ("phase_pulse", lambda x, y, u, a, c: (x + np.where((u + y + a) % 3 == 0, c, -c)) % 7),
]
