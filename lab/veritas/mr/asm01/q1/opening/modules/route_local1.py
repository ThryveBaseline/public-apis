"""
Q1 "PARK": the charge for one parking stay.

fee(start, minutes) -> str
"""


def _weekday_index(day: str) -> int:
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    return days.index(day)


def _is_weekday(day_index: int) -> bool:
    return day_index < 5


def _time_str_to_minutes(time_str: str) -> int:
    """Convert HH:MM to minutes from midnight."""
    parts = time_str.split(":")
    return int(parts[0]) * 60 + int(parts[1])


def _start_to_abs_minutes(start: str) -> int:
    """Convert start string to minutes from Monday 00:00."""
    day_part = start[:3]
    time_part = start[4:]
    day_index = _weekday_index(day_part)
    return day_index * 1440 + _time_str_to_minutes(time_part)


def _price_weekday_day_part(start_min: int, end_min: int) -> int:
    """
    Price a weekday day-part spanning [start_min, end_min) in minutes within a calendar day.
    start_min is minutes from midnight of that calendar day, in [0, 1440).
    end_min is minutes from midnight of that calendar day; the day-part ends before end_min.
    end_min can be 1440 (end of day) which is the same as 0 of next day,
    but here we treat the day-part as ending at end_min.
    If end_min == 1440, that means the day-part extends to midnight (end of day).
    """
    price = 0

    # Half-hours from 08:00 to 19:00: boundaries at 08:00, 08:30, ..., 18:30
    # Each half-hour [h, h+30) that the day-part touches costs 2.
    # Touches means: start_min < h+30 AND end_min > h
    h = 480  # 08:00
    while h < 1140:  # up to but not including 19:00 (1140 minutes)
        half_hour_end = h + 30
        if start_min < half_hour_end and end_min > h:
            price += 2
        h += 30

    # Hours from 00:00 to 08:00: boundaries 00:00, 01:00, ..., 07:00
    # Each hour [h, h+60) that the day-part touches costs 1.
    h = 0
    while h < 480:
        hour_end = h + 60
        if start_min < hour_end and end_min > h:
            price += 1
        h += 60

    # Hours from 19:00 to 24:00: boundaries 19:00, 20:00, ..., 23:00
    h = 1140
    while h < 1440:
        hour_end = h + 60
        if start_min < hour_end and end_min > h:
            price += 1
        h += 60

    return min(price, 30)


def fee(start: str, minutes: int) -> str:
    # --- Rule 1: Grace ---
    if minutes <= 30:
        return "0"

    start_abs = _start_to_abs_minutes(start)
    end_abs = start_abs + minutes

    # --- Rule 2: Day-parts (cut at midnights strictly inside) ---
    total_price = 0

    # Find all midnight boundaries strictly inside [start_abs, end_abs)
    # A midnight at position b = k*1440 is strictly inside if start_abs < b < end_abs.
    # First midnight strictly after start_abs:
    first_day = start_abs // 1440
    first_boundary = (first_day + 1) * 1440
    if first_boundary <= start_abs:
        first_boundary += 1440

    boundaries = []
    b = first_boundary
    while b < end_abs:
        boundaries.append(b)
        b += 1440

    # Build day-parts: segments between consecutive cut points
    cut_points = [start_abs] + boundaries + [end_abs]

    for i in range(len(cut_points) - 1):
        seg_start = cut_points[i]
        seg_end = cut_points[i + 1]

        # The day this segment belongs to:
        seg_start_day = seg_start // 1440
        seg_end_day = seg_end // 1440
        # The segment belongs to the day of its start (seg_start_day)
        day_index = seg_start_day % 7

        # Minutes within that calendar day for the segment
        seg_start_in_day = seg_start % 1440
        seg_end_in_day = seg_end % 1440

        # If seg_end_in_day == 0, it means the segment ends at midnight,
        # which is the end of the day (1440 minutes).
        if seg_end_in_day == 0:
            seg_end_in_day = 1440

        if _is_weekday(day_index):
            # Rule 3: Weekday day-part
            total_price += _price_weekday_day_part(seg_start_in_day, seg_end_in_day)
        else:
            # Rule 4: Weekend day-part
            total_price += 5

    # --- Rule 5: Sum -- already accumulated above ---

    # --- Rule 6: Long-stay cap ---
    # n = number of started 24-hour periods = minutes divided by 1440 rounded up
    n = (minutes + 1439) // 1440
    cap = 55 * n
    total_price = min(total_price, cap)

    # --- Rule 7: Early bird ---
    # If the stay begins on a weekday at 06:00 or later and before 08:00,
    # and its end falls on the same calendar day as its beginning, no later than 18:30,
    # its price is the lesser of 14 and the price from rule 6.
    start_day_index = _weekday_index(start[:3])
    start_time_minutes = _time_str_to_minutes(start[4:])

    if (
        _is_weekday(start_day_index)
        and 360 <= start_time_minutes < 480  # 06:00 (360) <= start < 08:00 (480)
    ):
        # End falls on the same calendar day as beginning
        end_same_day = (end_abs // 1440) == (start_abs // 1440)
        if end_same_day:
            end_time_minutes = end_abs % 1440
            if end_time_minutes <= 1110:  # 18:30 = 1110 minutes
                total_price = min(14, total_price)

    return str(total_price)
