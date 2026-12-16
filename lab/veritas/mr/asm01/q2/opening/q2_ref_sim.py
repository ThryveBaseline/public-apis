"""Q2 reference A: walks the units one by one. Integer arithmetic only."""
PRICE = {'A': 30, 'B': 45, 'C': 60, 'D': 80}

def charge(weight_g, zone, express):
    units = 0
    g = 0
    while g < weight_g:          # one unit per started 100 g
        units += 1
        g += 100
    total = 0
    for i in range(1, units + 1):
        if i <= 20:
            total += PRICE[zone]
        else:
            total += (PRICE[zone] * 3) // 2   # one and a half, rounded down per unit
    if zone in ('A', 'B') and total > 1500:
        total = 1500
    if express and not (zone == 'D' and units > 30):
        extra = 0
        while extra * 5 < total * 2:  # smallest whole cent >= 40 % of total
            extra += 1
        total += extra
    if total < 250:
        total = 250
    return total
