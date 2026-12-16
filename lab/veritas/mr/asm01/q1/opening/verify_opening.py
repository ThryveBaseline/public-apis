"""Check the Q1 opening against the salted commitment febedd5d...

Version 3 (2026-12-16). Version 1 is in commit 2f3d496a, version 2 in
e4afd456. The other lab reviewed both:
- Version 1 checked whatever modules were present, never read
  Q1_MANIFEST2.sha256, and its first line repeated a wrong chronology.
- Version 2 still ran q1_check.py and both references before checking
  their hashes, and ran them even after a failed commitment check. It
  checked only the lines present in the secondary manifest, so deleting
  the driver's line removed the driver's check while the driver still ran.
Version 3 checks every hash before it runs any code from this folder,
and stops at the first failed stage. It requires the exact entries of
both manifests. For the times and limits, see README.md, "Correction"
and "Second correction".

Run from this directory:  python3 -I verify_opening.py

Stage 1. Static checks. No code from this folder runs.
   1. The commitment is sha256(Q1_SALT.txt bytes + Q1_MANIFEST.sha256 bytes).
   2. The primary manifest holds exactly its ten entries, once each.
      Every file in it except the reference table hashes to its line.
      The contract one level up must be the committed contract.
   3. The secondary manifest holds exactly its three entries, once each.
      q1_compare.py and objective_Q1.txt hash to their lines. The
      expectations file is withheld from this repository, because it
      names the routes' models, so it is reported as NOT CHECKED. The
      objective, less its final newline, must also hash to the value the
      relay recorded for every task.
   4. modules/ holds exactly the four committed modules, each at the hash
      posted in the lab's thread before it was read or run. results/
      holds exactly their four records.
Stage 2. Runs only if stage 1 passed. q1_check.py rebuilds the reference
   table from the two references. They must agree on every input and on
   every hand example, and the table must hash to the manifest's
   q1_table.tsv line (3.4 MB, so it is not stored here).
Stage 3. Runs only if stage 2 passed. Each module is re-run over the
   whole domain by q1_compare.py and must reproduce its record exactly.

What these checks anchor. The primary manifest is bound by the
commitment, published at 00:35:07 UTC (GitHub's push time). The
objective is bound by the relay's own task records. The secondary
manifest was first made public when the round closed. So its entries for
the driver and the expectations rest on this lab's custody record, not
on a public anchor.
"""
import hashlib, json, os, re, subprocess, sys, tempfile

COMMITMENT = 'febedd5db0145bd3ced180f03d890fc45a574b4b5d3e81c68fcfa55663dd4769'
OBJECTIVE_AS_RECORDED_BY_RELAY = 'ade41c165d7a49c19d92dbcd780c42af55e77b6030897af33a54256d367e9145'
PRIMARY_ENTRIES = ['contract.md', 'CONTRACT_HASHED_AT.txt', 'HAND_EXAMPLES.tsv', 'HAND_EXAMPLES_AT.txt',
                   'q1_ref_sim.py', 'q1_ref_arith.py', 'q1_check.py', 'q1_table.tsv', 'q1_teeth.py', 'q1_teeth.json']
SECONDARY_ENTRIES = ['q1_compare.py', 'objective_Q1.txt', 'PLAN_AND_EXPECTATIONS.md']
WITHHELD = 'PLAN_AND_EXPECTATIONS.md'
EXPECTED_MODULES = {  # file -> sha256 posted in the lab's thread before the module was read or run
    'route_cli.py': 'e5a3bcb4200f75b53f758c832f2206bd9ba7161def4fc17dc82cfa448342d8c9',
    'route_hosted.py': '0cd5a1a34f6f1250dc8bcc5790ea0f68a765c6a60396ca6fc0607be32a8b6eec',
    'route_local1.py': '76de459e71b9fe9e721f978048312e02b3d6084b8bde0a88e829358fa6101384',
    'route_local2.py': '41a0ecdad51273501746352d72f9c6c7edd8310b9a36e892f57653f92eac51a6',
}
here = os.path.dirname(os.path.abspath(__file__))
j = lambda *p: os.path.join(here, *p)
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

def parse_manifest(name, expected):
    """Lines must be '<64 hex>  <name>'; names must be exactly `expected`, once each."""
    b = read(j(name))
    if b is None:
        check(name + ' is present', False)
        return {}
    entries, good = [], True
    for ln in b.decode('utf-8', 'replace').splitlines():
        m = re.fullmatch(r'([0-9a-f]{64})  (\S+)', ln)
        if not m:
            good = False
            continue
        entries.append((m.group(2), m.group(1)))
    names = [n for n, _ in entries]
    check('%s lines are well formed' % name, good)
    check('%s holds exactly its %d entries, once each' % (name, len(expected)),
          sorted(names) == sorted(expected) and len(set(names)) == len(names))
    return dict(entries)

print('-- Stage 1. static checks (no code from this folder runs)')
salt, man = read(j('Q1_SALT.txt')), read(j('Q1_MANIFEST.sha256'))
check('commitment = sha256(salt + manifest)', salt is not None and man is not None and sha(salt + man) == COMMITMENT)
prim = parse_manifest('Q1_MANIFEST.sha256', PRIMARY_ENTRIES)
for f in PRIMARY_ENTRIES:
    if f == 'q1_table.tsv':
        continue  # rebuilt and checked in stage 2
    p = os.path.join(here, '..', 'contract.md') if f == 'contract.md' else j(f)
    check('primary manifest line ' + f, f in prim and file_ok(p, prim[f]))
sec = parse_manifest('Q1_MANIFEST2.sha256', SECONDARY_ENTRIES)
for f in SECONDARY_ENTRIES:
    if f == WITHHELD:
        print('NOT CHECKED %s (withheld from this repository; the thread has it)' % f)
        continue
    check('secondary manifest line ' + f, f in sec and file_ok(j(f), sec[f]))
obj = read(j('objective_Q1.txt'))
check('objective less final newline = hash the relay recorded',
      obj is not None and obj.endswith(b'\n') and sha(obj[:-1]) == OBJECTIVE_AS_RECORDED_BY_RELAY)
try:
    present = sorted(f for f in os.listdir(j('modules')) if not f.startswith('__'))
    records = sorted(f for f in os.listdir(j('results')) if f.endswith('.json'))
except OSError:
    present, records = None, None
check('modules/ holds exactly the four committed modules', present == sorted(EXPECTED_MODULES))
check('results/ holds exactly their four records', records == sorted(m[:-3] + '.json' for m in EXPECTED_MODULES))
for m, h in sorted(EXPECTED_MODULES.items()):
    check('module %s = posted hash %s' % (m, h[:16]), file_ok(j('modules', m), h))
if not ok:
    stop('stage 1')

print('-- Stage 2. rebuild the reference table (runs q1_check.py and both references)')
tmp = tempfile.mkdtemp()
table = os.path.join(tmp, 'q1_table.tsv')
r = subprocess.run([sys.executable, '-I', j('q1_check.py'), j('q1_ref_sim.py'), j('q1_ref_arith.py'),
                    j('HAND_EXAMPLES.tsv'), table], capture_output=True, text=True, timeout=1200)
try:
    info = json.loads(r.stdout.strip().splitlines()[-1])
except (ValueError, IndexError):
    info = {}
check('two references agree on every input', info.get('A_vs_B_differ') == 0 and info.get('inputs') == 193536)
check('both references give every hand example', info.get('hand_mismatch') == 0 and info.get('hand_examples') == 18)
check('rebuilt table = primary manifest line q1_table.tsv', file_ok(table, prim['q1_table.tsv']))
if not ok:
    stop('stage 2')

print('-- Stage 3. re-run each module over the whole domain')
for m in sorted(EXPECTED_MODULES):
    out = os.path.join(tmp, m + '.json')
    subprocess.run([sys.executable, '-I', j('q1_compare.py'), j('modules', m), table, j('q1_teeth.py'), out],
                   capture_output=True, text=True, timeout=1200)
    try:
        got = json.load(open(out))
    except (OSError, ValueError):
        got = None
    want = json.load(open(j('results', m[:-3] + '.json')))
    check('module %s reproduces its record (%d differing)' % (m, want['differing']), got == want)

print('ALL PASS (expectations file not checked: withheld)' if ok else 'SOME CHECK FAILED')
sys.exit(0 if ok else 1)
