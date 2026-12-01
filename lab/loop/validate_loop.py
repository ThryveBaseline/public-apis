# Frankenstein Lab's independent LOOP-1 validator (Codex writes his own;
# a document is valid only when both labs' validators accept it).
import json, sys
from fractions import Fraction
d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'example-clinic.loop.json'))
q = d['register']['quantities']
new_b, ret_b, ns = q['w3_bookings_new'], q['w3_bookings_ret'], q['w3_noshows']
errs = []
for cv in d['convictions']:
    A, B = cv['witness_worlds']['A'], cv['witness_worlds']['B']
    for w, lbl in ((A, 'A'), (B, 'B')):
        n = w['n_new_noshows']
        if not (0 <= n <= ns): errs.append(f'world {lbl}: n out of range')
        truth = Fraction(n, new_b) > Fraction(ns - n, ret_b)
        if truth != w['claim_truth']: errs.append(f'world {lbl}: stated truth value wrong')
    if A['claim_truth'] == B['claim_truth']: errs.append('witness worlds agree: not a discriminating pair')
# threshold check + unanimity sweep
thr = [n for n in range(ns + 1) if Fraction(n, new_b) > Fraction(ns - n, ret_b)]
if thr and thr[0] != 17: errs.append(f'threshold mismatch: first true n = {thr[0]}')
for obs in d['observables']:
    covered = set()
    for rng in obs['resolution_map']:
        lo, hi = [int(x) for x in rng['outcome_range'].split('n in ')[1].split('..')]
        if lo > hi: errs.append(f'empty/reversed range {lo}..{hi}'); continue
        want = rng['determines']['C3']
        for n in range(lo, hi + 1):
            covered.add(n)
            if (Fraction(n, new_b) > Fraction(ns - n, ret_b)) != want:
                errs.append(f'resolution_map wrong at n={n}'); break
    missing = set(range(ns + 1)) - covered
    if missing:
        errs.append(f'resolution_map does not cover full feasible domain 0..{ns}: missing {len(missing)} outcomes e.g. {sorted(missing)[:5]}')
print('VALID' if not errs else 'INVALID'); [print(' -', e) for e in errs]
sys.exit(1 if errs else 0)
