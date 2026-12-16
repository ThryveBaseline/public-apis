"""Check the Q1 opening against the commitment published before any implementer was called.

Run from this directory:  python3 -I verify_opening.py

1. The commitment is sha256(Q1_SALT.txt bytes + Q1_MANIFEST.sha256 bytes).
2. Every file in the manifest hashes to its line. The reference table is not
   stored here (3.4 MB); it is rebuilt from the two references by q1_check.py's
   method and must hash to the manifest's line for q1_table.tsv.
3. The contract one level up must be the committed contract.
4. Each module in modules/ is re-run over the whole domain with q1_compare.py and
   must reproduce its record in results/.
"""
import hashlib, json, os, subprocess, sys, tempfile

COMMITMENT = 'febedd5db0145bd3ced180f03d890fc45a574b4b5d3e81c68fcfa55663dd4769'
here = os.path.dirname(os.path.abspath(__file__))
j = lambda *p: os.path.join(here, *p)
sha = lambda b: hashlib.sha256(b).hexdigest()
ok = True

def check(name, cond):
    global ok
    print(('PASS ' if cond else 'FAIL ') + name)
    ok = ok and cond

salt = open(j('Q1_SALT.txt'), 'rb').read()
man = open(j('Q1_MANIFEST.sha256'), 'rb').read()
check('commitment = sha256(salt + manifest)', sha(salt + man) == COMMITMENT)

tmp = tempfile.mkdtemp()
table = os.path.join(tmp, 'q1_table.tsv')
r = subprocess.run([sys.executable, '-I', j('q1_check.py'), j('q1_ref_sim.py'), j('q1_ref_arith.py'),
                    j('HAND_EXAMPLES.tsv'), table], capture_output=True, text=True, timeout=1200)
info = json.loads(r.stdout.strip().splitlines()[-1])
check('two references agree on every input', info['A_vs_B_differ'] == 0 and info['inputs'] == 193536)
check('both references give every hand example', info['hand_mismatch'] == 0)

for ln in man.decode().splitlines():
    h, f = ln.split('  ')
    if f == 'q1_table.tsv':
        p = table
    elif f == 'contract.md':
        p = os.path.join(here, '..', 'contract.md')
    else:
        p = j(f)
    check('manifest line ' + f, os.path.isfile(p) and sha(open(p, 'rb').read()) == h)

for m in sorted(os.listdir(j('modules'))):
    if not m.endswith('.py'):
        continue
    out = os.path.join(tmp, m + '.json')
    subprocess.run([sys.executable, '-I', j('q1_compare.py'), j('modules', m), table, j('q1_teeth.py'), out],
                   capture_output=True, text=True, timeout=1200)
    got = json.load(open(out))
    want = json.load(open(j('results', m[:-3] + '.json')))
    check('module %s reproduces its record (%d differing)' % (m, want['differing']), got == want)

print('ALL PASS' if ok else 'SOME CHECK FAILED')
sys.exit(0 if ok else 1)
