BASE = [2, 2, 3, 4, 5, 6]


def fare(a, b, age, peak):
    dist = max(a, b) - min(a, b)
    price = BASE[dist]
    if peak == 1 and dist >= 2:
        price = price + 1
    if age < 5:
        return "0"
    if age <= 15:
        price = (price + 1) // 2
    elif age >= 65 and peak == 0:
        price = price // 2
    if price > 6:
        price = 6
    return str(price)
