"""Q1 PARK: charge for one parking stay.

Contract-only implementation. Standard library only. Pure function.
"""

import math


def fee(start: str, minutes: int) -> str:
    """Return the charge for one parking stay in whole credits as a string."""
    # Parse start: "DDD HH:MM"
    day_str, time_str = start.split()
    hh, mm = map(int, time_str.split(":"))

    # Map day name to integer (0=Mon ... 6=Sun)
    day_map = {"Mon": 0, "Tue": 1, "Wed": 2, "Thu": 3, "Fri": 4, "Sat": 5, "Sun": 6}
    start_dow = day_map[day_str]  # dow of the calendar day containing the start

    # Convert to absolute minutes from an epoch (e.g., Mon 00:00 = day 0)
    start_total_minutes = start_dow * 24 * 60 + hh * 60 + mm
    end_total_minutes = start_total_minutes + minutes

    # Rule 1: Grace period — 30 minutes or less costs 0
    if minutes <= 30:
        return "0"

    # Rule 2: Day-parts — cut at every midnight strictly inside the stay.
    # A midnight occurs at absolute minute M where M % (24*60) == 0.
    # "Strictly inside" means the midnight is > start_total_minutes and < end_total_minutes.
    # Each piece belongs to the calendar day it lies in.

    # Find all midpoints (midnight boundaries) strictly inside the stay.
    # The first midnight after start:
    day_length = 24 * 60  # 1440 minutes
    first_midnight_after_start = ((start_total_minutes // day_length) + 1) * day_length

    # Collect midpoints strictly inside (start, end)
    midpoints = []
    mp = first_midnight_after_start
    while mp < end_total_minutes:
        midpoints.append(mp)
        mp += day_length

    # Build day-parts: pieces between boundaries
    boundaries = [start_total_minutes] + midpoints + [end_total_minutes]

    total_price = 0

    for i in range(len(boundaries) - 1):
        part_start = boundaries[i]
        part_end = boundaries[i + 1]

        # Determine the calendar day of this day-part.
        # The day index is part_start // 1440 (integer division, works for non-negative).
        # Since our epoch starts at Mon 00:00 and we never go negative, this is fine.
        cal_day_index = part_start // day_length
        dow = cal_day_index % 7  # 0=Mon ... 6=Sun

        if dow < 5:
            # Weekday pricing (Rule 3)
            price = _weekday_daypart_price(part_start, part_end)
        else:
            # Weekend pricing (Rule 4): flat 5 per day-part
            price = 5

        total_price += price

    # Rule 6: Long-stay cap
    n = math.ceil(minutes / 1440)
    cap = 55 * n
    if total_price > cap:
        total_price = cap

    # Rule 7: Early bird
    # If the stay begins on a weekday at 06:00 or later and before 08:00,
    # and its end falls on the same calendar day as its beginning, no later than 18:30,
    # its price is the lesser of 14 and the price from rule 6.
    #
    # "price from rule 6" means the price after applying rules 1-5 and then capping by rule 6.
    # We need to check if early bird applies and take min(14, cap).

    # Check: same calendar day for start and end
    start_cal_day = start_total_minutes // day_length
    end_cal_day = end_total_minutes // day_length
    same_day = (start_cal_day == end_cal_day)

    if same_day:
        # Start must be on a weekday, 06:00 <= start_time < 08:00
        start_dow_check = start_total_minutes % day_length
        start_hh = start_dow_check // 60
        start_mm_rem = start_dow_check % 60

        # Start dow must be weekday (0-4)
        start_dow_check2 = start_cal_day % 7
        if start_dow_check2 < 5 and start_hh >= 6 and start_hh < 8:
            # End no later than 18:30 on same day
            end_time_in_day = end_total_minutes % day_length
            end_hh = end_time_in_day // 60
            end_mm_rem = end_time_in_day % 60
            # "no later than 18:30" means end <= 18:30
            if end_hh < 18 or (end_hh == 18 and end_mm_rem <= 30):
                # Early bird applies: price = min(14, price_from_rule_6)
                early_bird_price = min(14, cap)
                total_price = early_bird_price

    return str(total_price)


def _weekday_daypart_price(part_start, part_end):
    """Compute the price of a weekday day-part (Rule 3).

    Each clock half-hour from 08:00 to 19:00 that the day-part touches costs 2.
    These are 08:00-08:30, 08:30-09:00, ..., 18:30-19:00.

    Each clock hour from 00:00 to 08:00 and from 19:00 to 24:00 that the day-part
    touches costs 1. These are 00:00-01:00, ..., 07:00-08:00, and
    19:00-20:00, ..., 23:00-24:00.

    The day-part's price is the sum of these, but no more than 30.
    """
    day_length = 24 * 60  # 1440 minutes

    # Get the time-of-day boundaries for this day-part (in minutes from midnight).
    # When a day-part ends exactly at midnight, tod_end should be 1440 (24:00), not 0.
    tod_start = part_start % day_length
    tod_end_raw = part_end % day_length
    tod_end = day_length if tod_end_raw == 0 else tod_end_raw

    price = 0

    # Half-hour slots from 08:00 to 19:00: each costs 2 if touched.
    # Slots: [08:00, 08:30), [08:30, 09:00), ..., [18:30, 19:00)
    # That's slots starting at 480, 510, 540, ..., 1110 (minutes from midnight).
    for slot_start in range(480, 1111, 30):  # 480=08:00, 1110=18:30
        slot_end = slot_start + 30
        # The day-part touches this half-hour if it covers at least one minute of it.
        # i.e., max(tod_start, slot_start) < min(tod_end, slot_end)
        if max(tod_start, slot_start) < min(tod_end, slot_end):
            price += 2

    # Hour slots from 00:00 to 08:00: each costs 1 if touched.
    # Slots: [00:00, 01:00), ..., [07:00, 08:00)
    for hour_start in range(0, 480, 60):  # 0 to 420 (07:00)
        hour_end = hour_start + 60
        if max(tod_start, hour_start) < min(tod_end, hour_end):
            price += 1

    # Hour slots from 19:00 to 24:00: each costs 1 if touched.
    # Slots: [19:00, 20:00), ..., [23:00, 24:00)
    for hour_start in range(1140, 1440, 60):  # 1140=19:00 to 1380=23:00
        hour_end = hour_start + 60
        if max(tod_start, hour_start) < min(tod_end, hour_end):
            price += 1

    # Cap at 30
    if price > 30:
        price = 30

    return price
