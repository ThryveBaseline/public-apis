"""Check the Q2 opening against the salted commitment a8e43b2c...

Built in the same form as the Q1 verifier, version 3. It checks every
hash before it runs any code from this folder, and it stops at the first
stage that fails. Both manifests must hold exactly their entries.

Run from this directory:  python3 -I verify_opening.py

Stage 1. Static checks. No code from this folder runs.
   1. The commitment one level up (Q2_COMMITMENT.txt) is the published
      value, and it equals sha256(Q2_SALT.txt bytes + Q2_MANIFEST.sha256 bytes).
   2. The primary manifest holds exactly its ten entries, once each. Every
      file in it hashes to its line, except the reference table, which is
      rebuilt in stage 2. The contract one level up must be the committed
      contract.
   3. The secondary manifest one level up (published in full before any
      route was called) has the published hash and exactly its three
      entries. q2_compare.py and objective_Q2.txt hash to their lines.
      The plan with expectations is withheld from this repository because
      it names the routes' models, so it is reported as NOT CHECKED. The
      thread has it. The objective, less its final newline, must hash to
      the value the relay recorded for every task.
   4. modules/ holds exactly the committed modules, each at the hash
      posted in the lab's thread before it was read or run. results/
      holds exactly their records.
Stage 2. Runs only if stage 1 passed. q2_check.py rebuilds the reference
   table from the two references. They must agree on every input and on
   every hand example, and the table must hash to the manifest's
   q2_table.tsv line.
Stage 3. Runs only if stage 2 passed. Each module is re-run over the
   whole domain by q2_compare.py and must reproduce its record exactly.

What these checks anchor. Both manifests and the task text were public
before any route was called (GitHub push event 55006091237,
2026-12-16T13:14:46Z). The module hashes were posted in the lab's thread
before each module was read or run; this repository cannot prove that
order by itself.
"""
import hashlib, json, os, re, subprocess, sys, tempfile

COMMITMENT = 'a8e43b2cffd5967c574015a7f641edd961d5bb0d11e104b0eec0bc0a8b0347e6'
MANIFEST2_PUBLISHED = '858b712d38f1760ea35a529682bc4e9d1dc1be4a41ba17642df406961497c4e3'
OBJECTIVE_AS_RECORDED_BY_RELAY = '4edecf5bdf8cbbc2d04bcb987fd61c09dbcf15fff7da88ad5c8048d6190e8389'
PRIMARY_ENTRIES = ['contract.md', 'CONTRACT_HASHED_AT.txt', 'HAND_EXAMPLES.tsv', 'HAND_EXAMPLES_AT.txt',
                   'q2_ref_sim.py', 'q2_ref_arith.py', 'q2_check.py', 'q2_table.tsv', 'q2_teeth.py', 'q2_teeth.json']
SECONDARY_ENTRIES = ['q2_compare.py', 'objective_Q2.txt', 'PLAN_AND_EXPECTATIONS.md']
WITHHELD = 'PLAN_AND_EXPECTATIONS.md'
UP = ['contract.md', 'objective_Q2.txt']  # these live one level up, published before dispatch
EXPECTED_MODULES = {  # file -> sha256 posted in the lab's thread before the module was read or run
    'route_x1_block1.py': 'dd3191f9e1fe3c152c6e24b0c56929c1c4ee7214798b113718a93de064b357b7',
    'route_x1_block2.py': '8b9b5fb443c5fa9cdeba33b1f6536b968163ba9e2aaa92986958ed00cbdecffb',
}  # route_x2 and route_x3 returned no module (transport timeouts), so they have no entry
here = os.path.dirname(os.path.abspath(__file__))
j = lambda *p: os.path.join(here, *p)
up = lambda f: os.path.join(here, '..', f)
sha = lambda b: hashlib.sha256(b).hexdigest()
ok = True

def check(name, cond):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name)
    ok = ok and bool(cond)
    return bool(cond)

def stop(stage):
    print('STOPPED after %s: a check failed. %s' % (
        stage, 'No code from this folder was run.' if stage == 'stage 1' else 'Later stages were not run.'))
    print('SOME CHECK FAILED')
    sys.exit(1)

def read(p):
    try:
        with open(p, 'rb') as fh:
            return fh.read()
    except OSError:
        return None

def file_ok(p, h):
    b = read(p)
    return b is not None and sha(b) == h

def parse_manifest(path, label, expected):
    """Lines must be '<64 hex>  <name>'; names must be exactly `expected`, once each."""
    b = read(path)
    if b is None:
        check(label + ' is present', False)
        return {}
    entries, good = [], True
    for ln in b.decode('utf-8', 'replace').splitlines():
        m = re.fullmatch(r'([0-9a-f]{64})  (\S+)', ln)
        if not m:
            good = False
            continue
        entries.append((m.group(2), m.group(1)))
    names = [n for n, _ in entries]
    check('%s lines are well formed' % label, good)
    check('%s holds exactly its %d entries, once each' % (label, len(expected)),
          sorted(names) == sorted(expected) and len(set(names)) == len(names))
    return dict(entries)

print('-- Stage 1. static checks (no code from this folder runs)')
pub = read(up('Q2_COMMITMENT.txt'))
check('published commitment file one level up = ' + COMMITMENT[:16], pub is not None and pub.strip() == COMMITMENT.encode())
salt, man = read(j('Q2_SALT.txt')), read(j('Q2_MANIFEST.sha256'))
check('commitment = sha256(salt + manifest)', salt is not None and man is not None and sha(salt + man) == COMMITMENT)
prim = parse_manifest(j('Q2_MANIFEST.sha256'), 'Q2_MANIFEST.sha256', PRIMARY_ENTRIES)
for f in PRIMARY_ENTRIES:
    if f == 'q2_table.tsv':
        continue  # rebuilt and checked in stage 2
    check('primary manifest line ' + f, f in prim and file_ok(up(f) if f in UP else j(f), prim[f]))
check('secondary manifest one level up = published hash ' + MANIFEST2_PUBLISHED[:16],
      file_ok(up('Q2_MANIFEST2.sha256'), MANIFEST2_PUBLISHED))
sec = parse_manifest(up('Q2_MANIFEST2.sha256'), 'Q2_MANIFEST2.sha256', SECONDARY_ENTRIES)
for f in SECONDARY_ENTRIES:
    if f == WITHHELD:
        print('NOT CHECKED %s (withheld from this repository; the thread has it)' % f)
        continue
    check('secondary manifest line ' + f, f in sec and file_ok(up(f) if f in UP else j(f), sec[f]))
obj = read(up('objective_Q2.txt'))
check('objective less final newline = hash the relay recorded',
      obj is not None and obj.endswith(b'\n') and sha(obj[:-1]) == OBJECTIVE_AS_RECORDED_BY_RELAY)
try:
    present = sorted(f for f in os.listdir(j('modules')) if not f.startswith('__'))
    records = sorted(f for f in os.listdir(j('results')) if f.endswith('.json'))
except OSError:
    present, records = None, None
check('modules/ holds exactly the %d committed modules' % len(EXPECTED_MODULES),
      bool(EXPECTED_MODULES) and present == sorted(EXPECTED_MODULES))
check('results/ holds exactly their records', records == sorted(m[:-3] + '.json' for m in EXPECTED_MODULES))
for m, h in sorted(EXPECTED_MODULES.items()):
    check('module %s = posted hash %s' % (m, h[:16]), file_ok(j('modules', m), h))
if not ok:
    stop('stage 1')

print('-- Stage 2. rebuild the reference table (runs q2_check.py and both references)')
tmp = tempfile.mkdtemp()
table = os.path.join(tmp, 'q2_table.tsv')
r = subprocess.run([sys.executable, '-I', j('q2_check.py'), j('q2_ref_sim.py'), j('q2_ref_arith.py'),
                    j('HAND_EXAMPLES.tsv'), table], capture_output=True, text=True, timeout=600)
try:
    info = json.loads(r.stdout.strip().splitlines()[-1])
except (ValueError, IndexError):
    info = {}
check('two references agree on every input', info.get('A_vs_B_differ') == 0 and info.get('inputs') == 40000)
check('both references give every hand example', info.get('hand_mismatch') == 0 and info.get('hand_examples') == 18)
check('rebuilt table = primary manifest line q2_table.tsv', file_ok(table, prim['q2_table.tsv']))
if not ok:
    stop('stage 2')

print('-- Stage 3. re-run each module over the whole domain')
for m in sorted(EXPECTED_MODULES):
    out = os.path.join(tmp, m[:-3] + '.json')
    subprocess.run([sys.executable, '-I', j('q2_compare.py'), j('modules', m), table, j('q2_teeth.py'), out],
                   capture_output=True, text=True, timeout=600)
    try:
        got = json.load(open(out))
    except (OSError, ValueError):
        got = None
    want = json.load(open(j('results', m[:-3] + '.json')))
    check('module %s reproduces its record (%d differing)' % (m, want['differing']), got == want)

print('ALL PASS (expectations file not checked: withheld)' if ok else 'SOME CHECK FAILED')
sys.exit(0 if ok else 1)
