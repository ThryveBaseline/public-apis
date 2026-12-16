"""Q3 misreadings derived from the contract text, each a variant of the reference.
fine(d, item, member, renewed, v) gives variant v; v=None is the reference reading. Run directly to write q3_teeth.json.
Two further readings were tried and change no input in this domain, so they are not listed:
a floating-point truncation of 0.8 * amount for SENIOR, and applying the ADULT waiver before the cap."""
VARIANTS = ['free_days_minus2', 'grace_then_all_days', 'renew_round_down', 'renew_halve_amount_up', 'weeks_on_days_late',
            'no_week_rule', 'child_round_up', 'senior_round_nearest', 'senior_ceil', 'child_full_cap',
            'cap_before_member', 'no_cap', 'waiver_all_members', 'waiver_upto_50', 'no_waiver']

def fine(d, item, member, renewed, v=None):
    rate = {'BOOK': 25, 'DVD': 100, 'MAG': 10}[item]
    if renewed and v != 'renew_halve_amount_up':
        rate = rate // 2 if v == 'renew_round_down' else (rate + 1) // 2
    c = max(0, d - (2 if v == 'free_days_minus2' else 3))
    if v == 'grace_then_all_days' and d > 3: c = d
    if v == 'weeks_on_days_late':
        days = c - d // 7
    elif v == 'no_week_rule':
        days = c
    else:
        days = 6 * (c // 7) + c % 7
    a = rate * days
    if renewed and v == 'renew_halve_amount_up': a = -(-a // 2)
    full = {'BOOK': 2000, 'DVD': 4500, 'MAG': 600}[item]
    cap = full if (member != 'CHILD' or v == 'child_full_cap') else full // 2
    if v == 'cap_before_member': a = min(a, cap)
    if member == 'CHILD':
        a = -(-a // 2) if v == 'child_round_up' else a // 2
    elif member == 'SENIOR':
        if v == 'senior_round_nearest': a = (a * 8 + 5) // 10
        elif v == 'senior_ceil': a = -(-a * 4 // 5)
        else: a = a * 4 // 5
    if v != 'no_cap': a = min(a, cap)
    hi = 50 if v == 'waiver_upto_50' else 49
    if v != 'no_waiver' and (member == 'ADULT' or v == 'waiver_all_members') and 1 <= a <= hi: a = 0
    return a

if __name__ == '__main__':
    import json, sys
    from math import lgamma, exp
    N = 36000
    inputs = [(d, i, m, r) for d in range(0, 2000) for i in ('BOOK', 'DVD', 'MAG') for m in ('CHILD', 'ADULT', 'SENIOR') for r in (False, True)]
    ref = {x: fine(*x) for x in inputs}
    hand = [l.rstrip('\n').split('\t') for l in open(sys.argv[1]) if l.strip() and not l.startswith('#')]
    hand = [((int(d), i, m, r == '1'), int(x)) for d, i, m, r, x, _ in hand]
    assert all(ref[k] == x for k, x in hand)
    lc = lambda n, k: lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1)
    out = {}; tables = {}
    for v in VARIANTS:
        t = {x: fine(*x, v) for x in inputs}
        ch = [x for x in inputs if t[x] != ref[x]]
        tables[v] = tuple(t[x] for x in inputs)
        out[v] = {'changed': len(ch), 'hand_catch': sum(1 for k, x in hand if t[k] != x),
                  'p_miss_without_replacement': {k: (exp(lc(N - len(ch), k) - lc(N, k)) if k <= N - len(ch) else 0.0) for k in (100, 1000, 10000)}}
    distinct = len(set(tables.values())) == len(VARIANTS) and all(out[v]['changed'] for v in VARIANTS)
    json.dump({'variants': out, 'all_distinct_and_nonempty': distinct}, open(sys.argv[2], 'w'), indent=1, sort_keys=True)
    for v in VARIANTS:
        o = out[v]; print('%-22s %6d  hand %d  pmiss %s' % (v, o['changed'], o['hand_catch'], ' '.join('%.3g' % o['p_miss_without_replacement'][k] for k in (100, 1000, 10000))))
    print('all_distinct_and_nonempty', distinct)
