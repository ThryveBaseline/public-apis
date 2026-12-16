"""Q1 "PARK": the charge for one parking stay.

Implements the contract from the task statement (marker ASM01-Q1-75c57e61e6f12927).

Public interface:
    fee(start: str, minutes: int) -> str

Pure: no clock, no randomness, no state, no input/output.  Standard library only.
"""

from __future__ import annotations

DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
WEEKDAY_END = 5  # Mon..Fri are indices 0..4; Sat/Sun are 5..6
MINUTES_PER_DAY = 24 * 60

GRACE_LIMIT = 30                    # rule 1: a stay of 30 minutes or less costs 0
DAY_PART_CAP = 30                   # rule 3: "...but no more than 30"
PERIOD_CAP_PER_DAY = 55             # rule 6: the price is no more than 55 x n
EARLY_BIRD_CEILING = 14             # rule 7
EARLY_BIRD_START_MIN = 6 * 60       # 06:00, inclusive
EARLY_BIRD_END_MIN = 8 * 60         # 08:00, exclusive
EARLY_BIRD_LATEST_END_MIN = 18 * 60 + 30  # 18:30, inclusive
PEAK_FIRST_MIN = 8 * 60             # 08:00
PEAK_LAST_MIN = 19 * 60             # 19:00, exclusive
OFF_PEAK_HOURS = tuple(range(0, 8)) + tuple(range(19, 24))  # 00-08 and 19-24

# Reading of the "touches" passage (Time section): "A stay or a piece of a
# stay touches a stretch of time if it covers at least one minute of that
# stretch."  I read this as any positive-length overlap, so a day-part that
# clips a clock block by even one minute prices the whole block once.  The
# two bullets of rule 3 are additive line items: the half-hours 08:00-19:00
# and the outer hours 00:00-08:00 / 19:00-24:00 overlap by construction,
# and the rules never say the bullets are mutually exclusive, so a minute in
# both counts once in each bullet.
def _touches(start_min: int, end_min: int, block_start: int, block_end: int) -> bool:
    """True iff [start_min, end_min) covers at least one minute of the block."""
    return start_min < block_end and block_start < end_min


def _parse_start(start: str):
    """Parse 'DDD HH:MM' into (day_index, minutes_since_midnight).

    Reading: the contract gives the format as 'DDD HH:MM' with HH 00-23 and
    MM one of 00/15/30/45, i.e. two-digit fields, so both fields must be two
    digits and their values are then checked.  Anything outside the permitted
    input raises ValueError; the contract does not define behaviour for
    out-of-contract input.
    """
    if not isinstance(start, str):
        raise ValueError("start must be a string 'DDD HH:MM'")
    parts = start.split()
    if len(parts) != 2:
        raise ValueError("start must be 'DDD HH:MM'")
    day_name, clock = parts
    try:
        day_index = DAYS.index(day_name)
    except ValueError:
        raise ValueError("unknown weekday: %r" % (day_name,)) from None
    try:
        hour_text, minute_text = clock.split(":")
        if len(hour_text) != 2 or len(minute_text) != 2:
            raise ValueError
        if not (hour_text.isdigit() and minute_text.isdigit()):
            raise ValueError
        hour = int(hour_text)
        minute = int(minute_text)
    except ValueError:
        raise ValueError("bad clock: %r" % (clock,)) from None
    if not 0 <= hour <= 23:
        raise ValueError("hour out of range: %r" % (hour_text,))
    if minute not in (0, 15, 30, 45):
        raise ValueError("minute not one of 00/15/30/45: %r" % (minute_text,))
    return day_index, hour * 60 + minute


def _parse_minutes(minutes: int) -> int:
    """Validate the permitted duration and return it unchanged.

    Reading: minutes is a whole number from 15 to 4320 that is a multiple of
    15.  Out-of-contract values raise ValueError (no behaviour is defined).
    """
    if isinstance(minutes, bool) or not isinstance(minutes, int):
        raise ValueError("minutes must be an int")
    if not 15 <= minutes <= 4320 or minutes % 15 != 0:
        raise ValueError("minutes must be a multiple of 15 in 15..4320")
    return minutes


def _weekday_daypart_price(start_min: int, end_min: int) -> int:
    """Price of one weekday day-part, before the 30 cap of rule 3."""
    price = 0
    # Rule 3, first bullet: each clock half-hour 08:00-08:30 through
    # 18:30-19:00 that the day-part touches costs 2 (22 such half-hours).
    for hour in range(PEAK_FIRST_MIN // 60, PEAK_LAST_MIN // 60):  # 8..18
        for offset in (0, 30):
            block_start = hour * 60 + offset
            if _touches(start_min, end_min, block_start, block_start + 30):
                price += 2
    # Rule 3, second bullet: each clock hour 00:00-08:00 and 19:00-24:00
    # that the day-part touches costs 1 (13 such hours).  Hours inside
    # 08:00-19:00 are deliberately NOT charged here; they appear only as
    # the two half-hours of rule 3's first bullet.
    for hour in OFF_PEAK_HOURS:
        block_start = hour * 60
        if _touches(start_min, end_min, block_start, block_start + 60):
            price += 1
    # Rule 3: "The day-part's price is the sum of these, but no more than 30."
    return min(price, DAY_PART_CAP)


def _daypart_price(day_index: int, start_min: int, end_min: int) -> int:
    """Price of one day-part lying wholly inside one calendar day."""
    # Rule 4: a Saturday or Sunday day-part costs 5, however long it is.
    if day_index >= WEEKDAY_END:
        return 5
    # Rule 3 for weekdays.
    return _weekday_daypart_price(start_min, end_min)


def fee(start: str, minutes: int) -> str:
    """Return the charge for one stay as a string of decimal digits.

    Reading of rule 2: "Cut the stay at every midnight that falls strictly
    inside it" together with "A stay that ends exactly at midnight has no
    day-part on the day that follows."  I treat the end boundary as
    exclusive, so a midnight equal to the end is not a cut and the piece
    stays on the preceding calendar day.

    Reading of rule 1: "A stay of 30 minutes or less costs 0" is measured on
    the whole stay's total duration, not per day-part, so a 30-minute stay
    that straddles a midnight still costs 0 and no later rule applies.

    Reading of rule 7: "its price is the lesser of 14 and the price from
    rule 6" means I first compute rules 2-6 (including the 55 x n cap) and
    then take min(14, that); the early bird does not re-run the day-part
    pricing.

    Reading of rule 6: n is minutes/1440 rounded up; the cap is applied
    after the day-parts are summed (rule 5) and before rule 7.
    """
    day_index, start_min = _parse_start(start)
    minutes = _parse_minutes(minutes)

    # Rule 1, applied before any day-part work: "A stay of 30 minutes or
    # less costs 0, and no later rule applies."
    if minutes <= GRACE_LIMIT:
        return "0"

    start_abs = day_index * MINUTES_PER_DAY + start_min
    end_abs = start_abs + minutes

    # Rule 2 + 5: split at midnights strictly inside the stay and sum the
    # day-parts.  The last day is (end_abs - 1) // 1440 because the end is
    # exclusive, so a stay ending exactly at midnight has no following day.
    price = 0
    first_day = start_abs // MINUTES_PER_DAY
    last_day = (end_abs - 1) // MINUTES_PER_DAY
    day = first_day
    while day <= last_day:
        day_start = day * MINUTES_PER_DAY
        piece_start = max(start_abs, day_start) - day_start
        piece_end = min(end_abs, day_start + MINUTES_PER_DAY) - day_start
        price += _daypart_price(day % 7, piece_start, piece_end)
        day += 1

    # Rule 6: n = ceil(minutes / 1440); price no more than 55 * n.
    # Note: with rule 3's 30-per-weekday-day-part and rule 4's 5 per
    # weekend day-part this cap is never binding for the permitted inputs,
    # but it is applied as written, in rule order.
    periods = (minutes + MINUTES_PER_DAY - 1) // MINUTES_PER_DAY
    if price > PERIOD_CAP_PER_DAY * periods:
        price = PERIOD_CAP_PER_DAY * periods

    # Rule 7: early bird.
    if (day_index < WEEKDAY_END
            and EARLY_BIRD_START_MIN <= start_min < EARLY_BIRD_END_MIN
            and end_abs < (day_index + 1) * MINUTES_PER_DAY
            and (end_abs - day_index * MINUTES_PER_DAY) <= EARLY_BIRD_LATEST_END_MIN):
        if price > EARLY_BIRD_CEILING:
            price = EARLY_BIRD_CEILING

    # Whole credits, decimal digits, no leading zeros ("0" for nothing).
    return str(price)
