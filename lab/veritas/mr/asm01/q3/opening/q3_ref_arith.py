"""Q3 reference B: closed form in integers."""
def fine(days_late, item, member, renewed):
    rate = {'BOOK': 25, 'DVD': 100, 'MAG': 10}[item]
    if renewed:
        rate = (rate + 1) // 2
    c = max(0, days_late - 3)
    weeks, rest = divmod(c, 7)
    amount = rate * (6 * weeks + rest)
    if member == 'CHILD':
        amount = amount // 2
        cap = {'BOOK': 1000, 'DVD': 2250, 'MAG': 300}[item]
    else:
        if member == 'SENIOR':
            amount = amount * 4 // 5
        cap = {'BOOK': 2000, 'DVD': 4500, 'MAG': 600}[item]
    amount = min(amount, cap)
    if member == 'ADULT' and 0 < amount < 50:
        return 0
    return amount
