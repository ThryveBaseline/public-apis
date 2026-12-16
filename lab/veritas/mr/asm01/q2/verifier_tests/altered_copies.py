"""Run the Q2 opening verifier on altered copies of the Q2 folder.

Usage: python3 -I altered_copies.py WORKDIR

Copies the Q2 folder (the published files one level up and opening/)
into WORKDIR/<case>/q2/, alters each copy in one way, runs the verifier
inside the copy, and prints the exit code, the last line, where it
stopped, and whether a marker file appeared. Where a case changes a
driver, reference, checker or the list of misreadings, the change is
one line at the top of that file that writes WORKDIR/<case>.MARKER when
the file runs.

Following the Q1 review, the cases alter manifest entries as well as
files. Several make a forgery consistent: they change a file and then
rewrite its manifest line, or change the salt and rewrite the
commitment file. Only the values fixed in the verifier (the commitment,
the published secondary manifest, the relay's objective hash and the
posted module hashes) can catch those. The case unaltered_control must
pass. WORKDIR must not exist yet.
"""
import hashlib, os, re, shutil, subprocess, sys

SRC = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
W = os.path.abspath(sys.argv[1])
os.makedirs(W)
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()

def marker(p, case):
    b = open(p).read()
    open(p, 'w').write("open(r'%s', 'w').write('ran')\n" % os.path.join(W, case + '.MARKER') + b)

def lines(p):
    return open(p).read().splitlines(True)

def drop_line(p, name):
    ls = lines(p)
    out = [l for l in ls if not l.rstrip('\n').endswith('  ' + name)]
    assert len(out) == len(ls) - 1
    open(p, 'w').write(''.join(out))

def dup_line(p, name):
    ls = lines(p)
    l = [x for x in ls if x.rstrip('\n').endswith('  ' + name)]
    assert len(l) == 1
    open(p, 'w').write(''.join(ls) + l[0])

def rehash_line(manifest, name, path):
    ls = lines(manifest)
    n = 0
    for i, l in enumerate(ls):
        if l.rstrip('\n').endswith('  ' + name):
            ls[i] = '%s  %s\n' % (sha(path), name); n += 1
    assert n == 1
    open(manifest, 'w').write(''.join(ls))

def forge_commitment(d):
    open(d + '/opening/Q2_SALT.txt', 'w').write('0' * 64 + '\n')
    c = hashlib.sha256(open(d + '/opening/Q2_SALT.txt', 'rb').read() + open(d + '/opening/Q2_MANIFEST.sha256', 'rb').read())
    open(d + '/Q2_COMMITMENT.txt', 'w').write(c.hexdigest() + '\n')

M2 = 'Q2_MANIFEST2.sha256'
CASES = {
    'unaltered_control': lambda d, c: None,  # must pass: the copying itself breaks nothing
    'missing_module': lambda d, c: os.remove(d + '/opening/modules/route_x1_block1.py'),
    'empty_modules': lambda d, c: [os.remove(d + '/opening/modules/' + f) for f in os.listdir(d + '/opening/modules')],
    'altered_module': lambda d, c: open(d + '/opening/modules/route_x1_block2.py', 'a').write('#\n'),
    'extra_module': lambda d, c: shutil.copy(d + '/opening/modules/route_x1_block1.py', d + '/opening/modules/route_x9.py'),
    'missing_record': lambda d, c: os.remove(d + '/opening/results/route_x1_block2.json'),
    'altered_driver': lambda d, c: marker(d + '/opening/q2_compare.py', c),
    'driver_line_deleted': lambda d, c: (marker(d + '/opening/q2_compare.py', c), drop_line(d + '/' + M2, 'q2_compare.py')),
    'driver_rehashed': lambda d, c: (marker(d + '/opening/q2_compare.py', c),
                                     rehash_line(d + '/' + M2, 'q2_compare.py', d + '/opening/q2_compare.py')),
    'objective_line_deleted': lambda d, c: drop_line(d + '/' + M2, 'objective_Q2.txt'),
    'objective_rehashed': lambda d, c: (open(d + '/objective_Q2.txt', 'a').write('x\n'),
                                        rehash_line(d + '/' + M2, 'objective_Q2.txt', d + '/objective_Q2.txt')),
    'manifest2_duplicate': lambda d, c: dup_line(d + '/' + M2, 'q2_compare.py'),
    'altered_reference': lambda d, c: marker(d + '/opening/q2_ref_arith.py', c),
    'reference_rehashed': lambda d, c: (marker(d + '/opening/q2_ref_arith.py', c),
                                        rehash_line(d + '/opening/Q2_MANIFEST.sha256', 'q2_ref_arith.py',
                                                    d + '/opening/q2_ref_arith.py')),
    'altered_checker': lambda d, c: marker(d + '/opening/q2_check.py', c),
    'altered_teeth': lambda d, c: marker(d + '/opening/q2_teeth.py', c),
    'altered_contract': lambda d, c: open(d + '/contract.md', 'a').write('\n'),
    'altered_salt': lambda d, c: open(d + '/opening/Q2_SALT.txt', 'a').write('x'),
    'forged_commitment': lambda d, c: forge_commitment(d),
}
for case in sorted(CASES):
    root = os.path.join(W, case, 'q2')
    shutil.copytree(SRC, root, ignore=shutil.ignore_patterns('__pycache__', 'verifier_tests'))
    for dp, dn, fn in os.walk(root):
        for f in fn:
            os.chmod(os.path.join(dp, f), 0o644)
    CASES[case](root, case)
    r = subprocess.run([sys.executable, '-I', 'verify_opening.py'], cwd=os.path.join(root, 'opening'),
                       capture_output=True, text=True, timeout=600)
    out = r.stdout.strip().splitlines()
    stopped = next((m.group(0) for m in map(re.compile(r'STOPPED after stage \d').search, out) if m), 'not stopped')
    print('%-24s rc=%d  %-20s %-22s marker %s' % (case, r.returncode, out[-1] if out else '(no output)', stopped,
          'APPEARED' if os.path.exists(os.path.join(W, case + '.MARKER')) else 'absent'))
