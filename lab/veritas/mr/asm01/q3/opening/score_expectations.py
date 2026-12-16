"""Brier score for the expectations written before Q3.

The plan was frozen before any route was called: its hash is the
PLAN_AND_EXPECTATIONS.md line of ../Q3_MANIFEST2.sha256, which GitHub
recorded at 21:21:07 UTC on 2026-12-16 (push event 55075046003); the
first task was queued at 21:22:14. The plan is withheld from this
repository because it names the routes' models; the lab's thread has
the full text. The statements are transcribed here with neutral route
labels. Q3's statements follow the three-part form (delivery,
correctness given delivery, joint), so they are not pooled with the
scores of Q1 and Q2, whose statements had a different form.

A conditional statement whose condition did not occur is void and is
not scored, as the plan declared.

Run: python3 -I score_expectations.py
"""
import json

Q3 = [  # (label, probability, outcome: True / False / None for void, basis)
    ('E1 route_y1 delivers', 0.85, True, 'reply in 2 s, one python block'),
    ('E2 route_y2 delivers', 0.55, True, 'reply in 6 s, one python block'),
    ('E3 route_y3 delivers', 0.60, False, 'provider HTTP 429 after 1 s, no output; no retry'),
    ('E4 route_y1 correct given delivery', 0.80, True, 'record: 0 of 36,000 differing, 0 exceptions, 3 identical runs'),
    ('E5 route_y2 correct given delivery', 0.65, True, 'record: 0 of 36,000 differing, 0 exceptions, 3 identical runs'),
    ('E6 route_y3 correct given delivery', 0.70, None, 'void: not delivered'),
    ('E7 at least two routes deliver', 0.65, True, 'route_y1 and route_y2'),
    ('E8 at least one route jointly successful', 0.80, True, 'route_y1 and route_y2'),
    ('E9 given a wrong module, every wrong module is wrong in rules 5-7 only', 0.60, None, 'void: no wrong module'),
    ('E10 given a wrong module, one matches a listed misreading exactly', 0.40, None, 'void: no wrong module'),
    ('E11 given a delivery, every delivered receipt names the declared model', 0.85, True,
     'both receipts name it; route_y2 reported empty token usage'),
    ('E12 route_y1 replies within 30 s given delivery', 0.80, True, 'relay start 21:22:14, finish 21:22:16'),
]
scored = [r for r in Q3 if r[2] is not None]
brier = sum((p - (1.0 if o else 0.0)) ** 2 for _, p, o, _ in scored) / len(scored)
for label, p, o, basis in Q3:
    print('Q3  p=%.2f  %-5s  %s  [%s]' % (p, 'void' if o is None else o, label, basis))
print(json.dumps({'Q3': {'statements': len(Q3), 'scored': len(scored), 'void': len(Q3) - len(scored),
                         'true': sum(1 for r in scored if r[2]), 'mean_probability_scored':
                         round(sum(r[1] for r in scored) / len(scored), 4), 'brier': round(brier, 4),
                         'brier_if_all_0.5': 0.25}}, indent=1))
