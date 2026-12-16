# Q2 "PARCEL": charge for one parcel
# Implementation follows the contract verbatim.

def charge(weight_g: int, zone: str, express: bool) -> int:
    # 1. Units (started 100 g)
    units = (weight_g + 99) // 100

    # 2. Unit price per zone
    base_price = {"A": 30, "B": 45, "C": 60, "D": 80}[zone]

    # 3. Heavy units (21st+ at 1.5×, rounded down)
    #    floor(base*1.5) == (base*3)//2
    heavy_price = (base_price * 3) // 2
    total = 0
    if units <= 20:
        total = units * base_price
    else:
        total = 20 * base_price + (units - 20) * heavy_price

    # 4. Cap for zones A and B
    if zone in ("A", "B") and total > 1500:
        total = 1500

    # 5. Express surcharge (40% rounded up), unless zone D >30 units
    if express and not (zone == "D" and units > 30):
        surcharge = (total * 40 + 99) // 100   # ceil(total*0.40)
        total += surcharge

    # 6. Minimum charge
    if total < 250:
        total = 250

    return total
