"""Q3 reference A: walks the late days one at a time; exact fractions for the member step."""
from fractions import Fraction
import math
RATE = {'BOOK': 25, 'DVD': 100, 'MAG': 10}
REPLACE = {'BOOK': 2000, 'DVD': 4500, 'MAG': 600}
SHARE = {'CHILD': Fraction(1, 2), 'SENIOR': Fraction(80, 100), 'ADULT': Fraction(1)}
def fine(days_late, item, member, renewed):
    rate = RATE[item]
    if renewed:
        rate = math.ceil(Fraction(rate, 2))
    amount = 0
    chargeable = 0
    for day in range(1, days_late + 1):
        if day <= 3:
            continue
        chargeable += 1
        if chargeable % 7 == 0:   # the 7th day of each complete group is not charged
            continue
        amount += rate
    f = math.floor(amount * SHARE[member])
    cap = REPLACE[item] if member != 'CHILD' else REPLACE[item] // 2
    f = min(f, cap)
    if member == 'ADULT' and 1 <= f <= 49:
        f = 0
    return int(f)
