# Q3 "LATE": the fine for one late library return
# Implementation according to the contract above.

def fine(days_late: int, item: str, member: str, renewed: bool) -> int:
    # 1. Chargeable days
    chargeable = max(0, days_late - 3)

    # 2. Daily rate (cents)
    base_rate = {"BOOK": 25, "DVD": 100, "MAG": 10}[item]

    # 3. Renewed items: halve, round up
    if renewed:
        daily = (base_rate + 1) // 2  # round up
    else:
        daily = base_rate

    # 4. Whole weeks: each 7 chargeable days counted as 6
    weeks, rem = divmod(chargeable, 7)
    charged_days = weeks * 6 + rem
    amount = daily * charged_days

    # 5. Member adjustments
    if member == "CHILD":
        amount = amount // 2                # round down
    elif member == "SENIOR":
        amount = amount * 80 // 100         # round down
    # ADULT: no change

    # 6. Cap
    cap = {"BOOK": 2000, "DVD": 4500, "MAG": 600}[item]
    if member == "CHILD":
        cap //= 2
    if amount > cap:
        amount = cap

    # 7. Small fines waiver for ADULT
    if member == "ADULT" and 1 <= amount <= 49:
        amount = 0

    return amount
