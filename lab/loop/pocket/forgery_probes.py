#!/usr/bin/env python3
"""Fable's first-user forgery probes against Ouroboros Pocket's check.py.

Run from a directory containing ouroboros.py, check.py, flx01-case.json and
result-blind.json (see FIRST-USER-REPORT.md). All five probes must be REJECTED.
"""
import copy
import json
import subprocess
import sys


def check(case_f, result_obj, ev_f=None, tag=""):
    json.dump(result_obj, open('forged.json', 'w'))
    cmd = [sys.executable, '-I', 'check.py', case_f, 'forged.json']
    if ev_f:
        cmd += ['--evidence', ev_f]
    out = json.loads(subprocess.run(cmd, capture_output=True, text=True).stdout)
    print(f"{tag}: valid={out['valid']} errors={out['errors'][:1]}")
    assert not out['valid'], tag
    return out


base = json.load(open('result-blind.json'))
worlds = json.load(open('flx01-case.json'))['worlds']

f1 = copy.deepcopy(base)
nodes = f1['lower_bound']['nodes']
refs = [(nid, t) for nid in nodes for t, r in nodes[nid]['replies'].items() if r['child']]
(n1, t1), (n2, t2) = refs[0], refs[-1]
nodes[n1]['replies'][t1]['child'] = nodes[n2]['replies'][t2]['child']
check('flx01-case.json', f1, tag='F1 cross-wired shared node')

f2 = copy.deepcopy(base)
f2['lower_bound']['nodes']['999'] = copy.deepcopy(list(f2['lower_bound']['nodes'].values())[0])
check('flx01-case.json', f2, tag='F2 unreachable padding node')

f3 = copy.deepcopy(base)
f3['optimal_worst_cost'] = 3
f3['next_test'] = 'CAL'
def a_branches(bval):
    return {w['readings']['A']: {'target': w['target']}
            for w in worlds if w['readings']['CAL'] == bval}
f3['policy'] = {'test': 'CAL', 'branches': {b: {'test': 'A', 'branches': a_branches(b)}
                                            for b in ('-1', '0', '1')}}
check('flx01-case.json', f3, tag='F3a inflated optimum, stale lower cert')

forged_nodes, counter = {}, [0]
COSTS = {'A': 1, 'B': 1, 'CAL': 2, 'EXACT_A': 4}
def build(belief, bound):
    nid = str(counter[0]); counter[0] += 1
    node = {'belief': [w['id'] for w in belief], 'bound': bound, 'replies': {}}
    forged_nodes[nid] = node
    for t in COSTS:
        groups = {}
        for w in belief:
            groups.setdefault(w['readings'][t], []).append(w)
        if len(groups) <= 1:
            continue
        out, sub = max(groups.items(), key=lambda kv: len(kv[1]))
        residual = bound - COSTS[t]
        node['replies'][t] = {'outcome': out,
                              'child': None if residual <= 0 else build(sub, residual)}
    return nid
f3['lower_bound'] = {'root': build(worlds, 3), 'nodes': forged_nodes}
check('flx01-case.json', f3, tag='F3b inflated optimum, hand-forged lower cert')

altered = json.load(open('flx01-case.json'))
altered['premises'][3] = 'All instruments are UNRELIABLE and the board bias is unbounded.'
json.dump(altered, open('flx01-altered.json', 'w'), indent=1)
check('flx01-altered.json', base, tag='F4a altered premise, stale digest')
print('ALL FIVE PROBES REJECTED — checker held.')
