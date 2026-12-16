"""Brier scores for the expectations written before each qualifying round.

Each statement was given a probability in a plan frozen before any route
was called: Q1's at 00:34:52 UTC, Q2's at 13:12:31 UTC on 2026-12-16.
Both plans are withheld from this repository because they name the
routes' models. Their hashes are in Q1_MANIFEST2.sha256 and
Q2_MANIFEST2.sha256, and the lab's thread has the full text. The
statements here are transcribed with neutral route labels. The outcome
of each is set from the round's records, as stated beside it.

Correction (2026-12-16, after the other lab's review): the first
sentence is wrong for Q1. Q1's plan was frozen at 00:34:52, 8 s after
its first two tasks were queued (00:34:44 and 00:34:45), and before
any module reached this lab (00:38:06). Q2's plan was frozen before its
first task. These scores cover the whole procedure, including delivery
and identity records, not coding accuracy alone.

Run: python3 -I score_expectations.py
"""
import json

Q1 = [  # (label, probability, outcome, basis)
    ('QX1 route_cli has 0 differing inputs', 0.60, True, 'record: 0 of 193,536'),
    ('QX2 route_hosted has 0 differing inputs', 0.35, True, 'record: 0 of 193,536'),
    ('QX3 route_local2 has 0 differing inputs', 0.30, False, 'record: 540 of 193,536'),
    ('QX4 route_local1 has 0 differing inputs', 0.35, True, 'record: 0 of 193,536'),
    ('QX5 at least one route run has a difference', 0.75, True, 'route_local2'),
    ('QX6 given a route with differences, its difference set is exactly one frozen misreading', 0.30, True,
     'route_local2 = eb_flat exactly'),
    ('QX7 no route raises an exception on any input', 0.80, True, 'all records: 0 exceptions'),
]
Q2 = [
    ('QY1 route_x1 agrees on all 40,000 inputs', 0.55, True, 'both blocks: 0 differing'),
    ('QY2 route_x2 agrees on all 40,000 inputs', 0.45, False, 'no module: two transport timeouts'),
    ('QY3 route_x3 agrees on all 40,000 inputs', 0.45, False, 'no module: two transport timeouts'),
    ('QY4 route_x2 and route_x3 produce identical tables', 0.50, False, 'neither produced a table'),
    ('QY5 every module that fails differs as exactly one frozen misreading (vacuous if none fails)', 0.45, True,
     'vacuous: no module failed'),
    ('QY6 at least one route returns no usable module', 0.30, True, 'route_x2 and route_x3'),
    ('QY7 every receipt names the declared served model', 0.75, False,
     'the failed receipts name no model'),
    ('QY8 every module that fails also fails a hand example (vacuous if none fails)', 0.80, True,
     'vacuous: no module failed'),
]

def brier(rows):
    return sum((p - (1.0 if o else 0.0)) ** 2 for _, p, o, _ in rows) / len(rows)

out = {}
for name, rows in (('Q1', Q1), ('Q2', Q2), ('Q1+Q2', Q1 + Q2)):
    out[name] = {'statements': len(rows), 'true': sum(o for _, _, o, _ in rows),
                 'mean_probability': round(sum(p for _, p, _, _ in rows) / len(rows), 4),
                 'brier': round(brier(rows), 4), 'brier_if_all_0.5': 0.25}
for name, rows in (('Q1', Q1), ('Q2', Q2)):
    for label, p, o, basis in rows:
        print('%s  p=%.2f  %-5s  %s  [%s]' % (name, p, o, label, basis))
print(json.dumps(out, indent=1))
