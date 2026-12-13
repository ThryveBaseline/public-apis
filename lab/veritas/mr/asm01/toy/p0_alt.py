def fare(a, b, age, peak):
    d = abs(a - b)
    p = {0: 2, 1: 2, 2: 3, 3: 4, 4: 5, 5: 6}[d]
    p += 1 if (peak and d > 1) else 0
    if age <= 4:
        p = 0
    elif 5 <= age <= 15:
        p = -(-p // 2)
    elif age > 64 and not peak:
        p = p // 2
    return str(min(p, 6))
