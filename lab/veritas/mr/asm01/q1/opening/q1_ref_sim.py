"""Q1 reference A: minute-by-minute simulation of the contract."""
_DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']


def fee(start, minutes):
    day, hm = start.split(' ')
    di = _DAYS.index(day)
    h, m = int(hm[:2]), int(hm[3:])
    s = di * 1440 + h * 60 + m
    if minutes <= 30:                      # rule 1
        return '0'
    touched = {}
    for t in range(s, s + minutes):        # every covered minute
        dabs, mod = divmod(t, 1440)
        if dabs % 7 >= 5:
            blk = ('W', 0)
        elif 480 <= mod < 1140:
            blk = ('H', mod // 30)
        else:
            blk = ('N', mod // 60)
        touched.setdefault(dabs, set()).add(blk)
    total = 0
    for dabs, blks in touched.items():     # rules 2-5
        if dabs % 7 >= 5:
            total += 5
        else:
            total += min(sum(2 if b[0] == 'H' else 1 for b in blks), 30)
    n = -(-minutes // 1440)                # rule 6
    total = min(total, 55 * n)
    e = s + minutes                        # rule 7
    if di < 5 and 360 <= h * 60 + m < 480 and e // 1440 == s // 1440 and e % 1440 <= 1110:
        total = min(14, total)
    return str(total)
