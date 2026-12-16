def fine(days_late: int, item: str, member: str, renewed: bool) -> int:
    # Rule 1: chargeable days
    chargeable = max(0, days_late - 3)

    # Rule 2: base daily rate
    rates = {"BOOK": 25, "DVD": 100, "MAG": 10}
    daily = rates[item]

    # Rule 3: renewed halves rate, rounded up
    if renewed:
        daily = (daily + 1) // 2

    # Rule 4: whole weeks charged as 6 days
    weeks = chargeable // 7
    rem = chargeable % 7
    charged_days = weeks * 6 + rem
    amount = daily * charged_days

    # Rule 5: member discount
    if member == "CHILD":
        amount //= 2
    elif member == "SENIOR":
        amount = (amount * 80) // 100

    # Rule 6: cap by replacement cost
    caps = {"BOOK": 2000, "DVD": 4500, "MAG": 600}
    cap = caps[item]
    if member == "CHILD":
        cap //= 2
    if amount > cap:
        amount = cap

    # Rule 7: ADULT small fine waiver
    if member == "ADULT" and 1 <= amount <= 49:
        amount = 0

    return amount
