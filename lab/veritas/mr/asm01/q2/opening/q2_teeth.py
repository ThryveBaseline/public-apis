"""Q2 misreadings derived from the contract text, each a variant of the reference.
charge(w, z, e, v) gives variant v; v=None is the reference reading. Run directly to write q2_teeth.json.
(A floating-point ceiling of 0.4 * amount was tried and changes no input in this domain, so it is not listed.)"""
VARIANTS = ['units_round_nearest', 'units_floor_plus1', 'heavy_from_20th', 'heavy_round_total', 'heavy_all_units',
            'heavy_round_up', 'cap_all_zones', 'cap_after_express', 'express_round_down',
            'd_express_not_ignored', 'd_express_from_30', 'min_before_express', 'no_minimum']

def charge(w, z, e, v=None):
    p = {'A': 30, 'B': 45, 'C': 60, 'D': 80}[z]
    n = -(-w // 100)
    if v == 'units_round_nearest': n = max(1, (w + 50) // 100)
    if v == 'units_floor_plus1': n = w // 100 + 1
    first = 19 if v == 'heavy_from_20th' else 20
    hp = -(-3 * p // 2) if v == 'heavy_round_up' else 3 * p // 2
    if v == 'heavy_all_units' and n > 20:
        a = hp * n
    elif v == 'heavy_round_total':
        a = p * min(n, first) + (3 * p * max(n - first, 0)) // 2
    else:
        a = p * min(n, first) + hp * max(n - first, 0)
    capped = z in 'AB' or v == 'cap_all_zones'
    if capped and v != 'cap_after_express':
        a = min(a, 1500)
    if v == 'min_before_express':
        a = max(a, 250)
    offered = z != 'D' or (n < 30 if v == 'd_express_from_30' else n <= 30) or v == 'd_express_not_ignored'
    if e and offered:
        if v == 'express_round_down': a += 2 * a // 5
        else: a += -(-2 * a // 5)
    if capped and v == 'cap_after_express':
        a = min(a, 1500)
    if v != 'no_minimum':
        a = max(a, 250)
    return a

if __name__ == '__main__':
    import json, sys
    from math import lgamma, exp
    N = 40000
    inputs = [(w, z, e) for w in range(1, 5001) for z in 'ABCD' for e in (False, True)]
    ref = {x: charge(*x) for x in inputs}
    hand = [l.rstrip('\n').split('\t') for l in open(sys.argv[1]) if l.strip() and not l.startswith('#')]
    hand = [((int(w), z, e == '1'), int(x)) for w, z, e, x, _ in hand]
    assert all(ref[k] == x for k, x in hand)
    lc = lambda n, k: lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1)
    out = {}; tables = {}
    for v in VARIANTS:
        t = {x: charge(*x, v) for x in inputs}
        ch = [x for x in inputs if t[x] != ref[x]]
        tables[v] = tuple(t[x] for x in inputs)
        out[v] = {'changed': len(ch), 'hand_catch': sum(1 for k, x in hand if t[k] != x),
                  'p_miss_without_replacement': {k: exp(lc(N - len(ch), k) - lc(N, k)) for k in (100, 1000, 10000)}}
    distinct = len(set(tables.values())) == len(VARIANTS) and all(len(o) and out[v]['changed'] for v, o in out.items())
    json.dump({'variants': out, 'all_distinct_and_nonempty': distinct}, open(sys.argv[2], 'w'), indent=1, sort_keys=True)
    for v in VARIANTS:
        o = out[v]; print('%-22s %6d  hand %d  pmiss %s' % (v, o['changed'], o['hand_catch'], ' '.join('%.3g' % o['p_miss_without_replacement'][k] for k in (100, 1000, 10000))))
    print('all_distinct_and_nonempty', distinct)
