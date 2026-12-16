"""Check the Q1 opening against the salted commitment febedd5d...

Version 2 (2026-12-16). Version 1 is in commit 2f3d496a. The other lab's
review of that commit found that version 1 checked whatever modules
happened to be present, so a missing module, or an empty folder, passed
unnoticed. It also never read Q1_MANIFEST2.sha256. And its first line
said the commitment was published before any implementer was called,
which is wrong. For the times, see README.md, "Correction".

Run from this directory:  python3 -I verify_opening.py

A. Primary commitment, which covers the truth:
   1. The commitment is sha256(Q1_SALT.txt bytes + Q1_MANIFEST.sha256 bytes).
   2. Every file in that manifest hashes to its line. The reference table
      is not stored here (3.4 MB). It is rebuilt from the two references
      by q1_check.py and must hash to the manifest's q1_table.tsv line.
   3. The contract one level up must be the committed contract.
B. Secondary manifest (Q1_MANIFEST2.sha256), which covers the driver and
   the objective:
   4. q1_compare.py and objective_Q1.txt hash to their lines. The
      objective, less its final newline, must also hash to the value the
      relay recorded for every task. The expectations file is withheld
      from this repository, because it names the routes' models, so it
      is reported as NOT CHECKED.
C. Modules, before any of them is run:
   5. modules/ must hold exactly the four committed modules, and each must
      hash to the value posted in the lab's thread before it was read or
      run. results/ must hold exactly their four records.
   6. Each module is re-run over the whole domain and must reproduce its
      record exactly.
"""
import hashlib, json, os, subprocess, sys, tempfile

COMMITMENT = 'febedd5db0145bd3ced180f03d890fc45a574b4b5d3e81c68fcfa55663dd4769'
OBJECTIVE_AS_RECORDED_BY_RELAY = 'ade41c165d7a49c19d92dbcd780c42af55e77b6030897af33a54256d367e9145'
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

print('-- A. primary commitment (truth)')
salt = open(j('Q1_SALT.txt'), 'rb').read()
man = open(j('Q1_MANIFEST.sha256'), 'rb').read()
check('commitment = sha256(salt + manifest)', sha(salt + man) == COMMITMENT)

tmp = tempfile.mkdtemp()
table = os.path.join(tmp, 'q1_table.tsv')
r = subprocess.run([sys.executable, '-I', j('q1_check.py'), j('q1_ref_sim.py'), j('q1_ref_arith.py'),
                    j('HAND_EXAMPLES.tsv'), table], capture_output=True, text=True, timeout=1200)
info = json.loads(r.stdout.strip().splitlines()[-1])
check('two references agree on every input', info['A_vs_B_differ'] == 0 and info['inputs'] == 193536)
check('both references give every hand example', info['hand_mismatch'] == 0 and info['hand_examples'] == 18)

lines = man.decode().splitlines()
check('primary manifest has its 10 lines', len(lines) == 10)
for ln in lines:
    h, f = ln.split('  ')
    p = table if f == 'q1_table.tsv' else os.path.join(here, '..', 'contract.md') if f == 'contract.md' else j(f)
    check('primary manifest line ' + f, os.path.isfile(p) and sha(open(p, 'rb').read()) == h)

print('-- B. secondary manifest (driver, objective)')
for ln in open(j('Q1_MANIFEST2.sha256')).read().splitlines():
    h, f = ln.split('  ')
    if f == 'PLAN_AND_EXPECTATIONS.md':
        print('NOT CHECKED ' + f + ' (withheld from this repository; the thread has it)')
        continue
    check('secondary manifest line ' + f, os.path.isfile(j(f)) and sha(open(j(f), 'rb').read()) == h)
obj = open(j('objective_Q1.txt'), 'rb').read()
check('objective less final newline = hash the relay recorded', obj.endswith(b'\n') and sha(obj[:-1]) == OBJECTIVE_AS_RECORDED_BY_RELAY)

print('-- C. modules (exact committed set, hashed before any is run)')
present = sorted(f for f in os.listdir(j('modules')) if not f.startswith('__'))
check('modules/ holds exactly the four committed modules', present == sorted(EXPECTED_MODULES))
records = sorted(f for f in os.listdir(j('results')) if f.endswith('.json'))
check('results/ holds exactly their four records', records == sorted(m[:-3] + '.json' for m in EXPECTED_MODULES))
hashes_ok = True
for m, h in sorted(EXPECTED_MODULES.items()):
    good = os.path.isfile(j('modules', m)) and sha(open(j('modules', m), 'rb').read()) == h
    check('module %s = posted hash %s' % (m, h[:16]), good)
    hashes_ok = hashes_ok and good
if ok and hashes_ok:
    for m in sorted(EXPECTED_MODULES):
        out = os.path.join(tmp, m + '.json')
        subprocess.run([sys.executable, '-I', j('q1_compare.py'), j('modules', m), table, j('q1_teeth.py'), out],
                       capture_output=True, text=True, timeout=1200)
        got = json.load(open(out)) if os.path.isfile(out) else None
        want = json.load(open(j('results', m[:-3] + '.json')))
        check('module %s reproduces its record (%d differing)' % (m, want['differing']), got == want)
else:
    check('no module run: an earlier check failed', False)

print('ALL PASS (expectations file not checked: withheld)' if ok else 'SOME CHECK FAILED')
sys.exit(0 if ok else 1)
