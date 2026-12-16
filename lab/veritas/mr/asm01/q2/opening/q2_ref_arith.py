"""Q2 reference B: closed form. Integer arithmetic only."""
def charge(weight_g, zone, express):
    p = {'A': 30, 'B': 45, 'C': 60, 'D': 80}[zone]
    n = -(-weight_g // 100)
    a = p * min(n, 20) + (3 * p // 2) * max(n - 20, 0)
    if zone in 'AB':
        a = min(a, 1500)
    if express and (zone != 'D' or n <= 30):
        a += -(-2 * a // 5)
    return max(a, 250)
