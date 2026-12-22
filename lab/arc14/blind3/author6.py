import numpy as np

WORLDS = [
    ("mean_of_three", lambda x, y, u, a, c: ((x + y + u) // 3) % 7),
    ("residue_gate", lambda x, y, u, a, c: np.where(((x + u) ** 3) % 7 == 1, (x + u) % 7, (x - u) % 7)),
    ("bit_count_step", lambda x, y, u, a, c: (x + a * (u % 2 + (u // 2) % 2 + (u // 4) % 2)) % 7),
    ("flip_on_rise", lambda x, y, u, a, c: np.where(x > y, (x - u) % 7, (x + u) % 7)),
]
