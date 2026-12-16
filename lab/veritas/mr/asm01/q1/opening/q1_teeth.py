"""How many inputs each plausible misreading of Q1 changes (custody)."""
import json
_IDX = {'Mon': 0, 'Tue': 1, 'Wed': 2, 'Thu': 3, 'Fri': 4, 'Sat': 5, 'Sun': 6}
def _blocks(a, b, lo, hi, w, rel=None):
    x, y = max(a, lo), min(b, hi)
    if y <= x: return 0
    if rel is not None:  # blocks counted from the stay's own start, not the clock
        return -(-(y - x) // w)
    return (y - 1) // w - x // w + 1
def fee(start, minutes, v=None):
    wd = _IDX[start[:3]]; clock = int(start[4:6]) * 60 + int(start[7:9])
    if (minutes < 30 if v == 'grace_strict' else minutes <= 30): return 0
    begin = wd * 1440 + clock; end = begin + minutes; price = 0; k = begin // 1440
    lastk = (end // 1440) if v == 'midnight_part' else None
    while k * 1440 < end or (lastk is not None and k <= lastk):
        a = max(begin, k * 1440) - k * 1440; b = min(end, (k + 1) * 1440) - k * 1440
        if k % 7 in (5, 6): price += 5
        else:
            rel = 1 if v == 'blocks_from_start' else None
            day = 2 * _blocks(a, b, 480, 1140, 30, rel); night = _blocks(a, b, 0, 480, 60, rel) + _blocks(a, b, 1140, 1440, 60, rel)
            if v == 'cap_day_only': price += min(day, 30) + night
            elif v == 'no_day_cap': price += day + night
            else: price += min(day + night, 30)
        k += 1
    periods = (minutes + 1439) // 1440
    if v == 'cap_per_calendar_day': periods = (end - 1) // 1440 - begin // 1440 + 1
    if v == 'cap_floor': periods = max(1, minutes // 1440)
    if v != 'no_long_cap': price = min(price, 55 * periods)
    if wd <= 4 and 360 <= clock < 480 and v != 'no_early_bird':
        same = (end // 1440) == (begin // 1440)
        ok = (end - (begin // 1440) * 1440 <= 1110) if v == 'eb_any_day' else (same and end - (begin // 1440) * 1440 <= 1110)
        if v == 'eb_before_cap': pass
        if ok: price = 14 if v == 'eb_flat' else min(price, 14)
    return price
days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
inputs = [('%s %02d:%02d' % (d, h, m), mi) for d in days for h in range(24) for m in (0, 15, 30, 45) for mi in range(15, 4321, 15)]
base = [fee(s, mi) for s, mi in inputs]
res = {}
for v in ['grace_strict', 'midnight_part', 'blocks_from_start', 'cap_day_only', 'no_day_cap', 'cap_per_calendar_day', 'cap_floor', 'no_long_cap', 'no_early_bird', 'eb_flat']:
    res[v] = sum(1 for (s, mi), b in zip(inputs, base) if fee(s, mi, v) != b)
binds = {'grace': sum(1 for s, mi in inputs if mi <= 30),
         'zero_nonzero_after_grace': sum(1 for b, (s, mi) in zip(base, inputs) if mi > 30 and b == 0)}
print(json.dumps({'changed_inputs_by_misreading': res, 'binds': binds}, indent=1))
