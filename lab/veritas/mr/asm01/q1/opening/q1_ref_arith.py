"""Q1 reference B: interval arithmetic per day-part, written apart from A."""
_IDX = {'Mon': 0, 'Tue': 1, 'Wed': 2, 'Thu': 3, 'Fri': 4, 'Sat': 5, 'Sun': 6}


def _blocks(a, b, lo, hi, width):
    """Number of width-minute clock blocks inside [lo, hi) touched by [a, b)."""
    x, y = max(a, lo), min(b, hi)
    if y <= x:
        return 0
    return (y - 1) // width - x // width + 1


def fee(start, minutes):
    wd = _IDX[start[:3]]
    clock = int(start[4:6]) * 60 + int(start[7:9])
    if minutes <= 30:
        return '0'
    begin = wd * 1440 + clock
    end = begin + minutes
    price = 0
    k = begin // 1440
    while k * 1440 < end:
        a = max(begin, k * 1440) - k * 1440
        b = min(end, (k + 1) * 1440) - k * 1440
        if k % 7 in (5, 6):
            price += 5
        else:
            part = (2 * _blocks(a, b, 480, 1140, 30)
                    + _blocks(a, b, 0, 480, 60)
                    + _blocks(a, b, 1140, 1440, 60))
            price += 30 if part > 30 else part
        k += 1
    periods = (minutes + 1439) // 1440
    if price > 55 * periods:
        price = 55 * periods
    if wd <= 4 and 6 * 60 <= clock < 8 * 60:
        same_day = (end // 1440) == (begin // 1440)
        if same_day and end - (begin // 1440) * 1440 <= 18 * 60 + 30:
            price = min(price, 14)
    return '%d' % price
