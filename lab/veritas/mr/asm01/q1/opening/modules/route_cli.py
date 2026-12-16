def fee(start: str, minutes: int) -> str:
    """Return the parking charge in whole credits for a permitted input."""
    if minutes <= 30:
        return "0"

    day_text, clock_text = start.split()
    hour_text, minute_text = clock_text.split(":")
    start_day = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun").index(
        day_text
    )
    start_minute = int(hour_text) * 60 + int(minute_text)

    day = start_day
    part_start = start_minute
    remaining = minutes
    total = 0

    while remaining > 0:
        duration = min(remaining, 1440 - part_start)
        part_end = part_start + duration

        if day >= 5:
            part_price = 5
        else:
            part_price = 0

            # Half-open intervals overlap exactly when these inequalities hold.
            for slot_start in range(480, 1140, 30):
                if part_start < slot_start + 30 and slot_start < part_end:
                    part_price += 2

            for slot_start in range(0, 480, 60):
                if part_start < slot_start + 60 and slot_start < part_end:
                    part_price += 1

            for slot_start in range(1140, 1440, 60):
                if part_start < slot_start + 60 and slot_start < part_end:
                    part_price += 1

            part_price = min(part_price, 30)

        total += part_price
        remaining -= duration
        day = (day + 1) % 7
        part_start = 0

    started_periods = (minutes + 1439) // 1440
    total = min(total, 55 * started_periods)

    # An end offset at most 18:30 is necessarily on the starting calendar day.
    end_offset = start_minute + minutes
    if (
        start_day < 5
        and 360 <= start_minute < 480
        and end_offset <= 1110
    ):
        total = min(total, 14)

    return str(total)
