"""Run a Q1 opening verifier on altered copies of the opening.

Usage: python3 -I altered_copies.py WORKDIR [VERIFIER]

Copies ../contract.md and ../opening into WORKDIR/<case>/q1/, alters
each copy in one way, runs the verifier inside the copy, and prints the
exit code, the last line, where it stopped, and whether a marker file
appeared. Where a case changes a driver, reference or checker, the
change is one line at the top of the file that writes the marker
WORKDIR/<case>.MARKER when that file runs. VERIFIER, if given, replaces
the copy's verify_opening.py (used for the control on version 2).
WORKDIR must not exist yet.
"""
import os, re, shutil, subprocess, sys

SRC = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
W = os.path.abspath(sys.argv[1])
VERIFIER = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else None
os.makedirs(W)

def marker(p, case):
    b = open(p).read()
    open(p, 'w').write("open(r'%s', 'w').write('ran')\n" % os.path.join(W, case + '.MARKER') + b)

def drop_line(p, name):
    ls = open(p).read().splitlines(True)
    out = [l for l in ls if not l.rstrip('\n').endswith('  ' + name)]
    assert len(out) == len(ls) - 1
    open(p, 'w').write(''.join(out))

def dup_line(p, name):
    ls = open(p).read().splitlines(True)
    l = [x for x in ls if x.rstrip('\n').endswith('  ' + name)]
    assert len(l) == 1
    open(p, 'w').write(''.join(ls) + l[0])

CASES = {
    'missing_module': lambda d, c: os.remove(d + '/modules/route_cli.py'),
    'empty_modules': lambda d, c: [os.remove(d + '/modules/' + f) for f in os.listdir(d + '/modules')],
    'altered_module': lambda d, c: open(d + '/modules/route_local1.py', 'a').write('#\n'),
    'extra_module': lambda d, c: shutil.copy(d + '/modules/route_cli.py', d + '/modules/route_extra.py'),
    'missing_record': lambda d, c: os.remove(d + '/results/route_hosted.json'),
    'altered_driver': lambda d, c: marker(d + '/q1_compare.py', c),
    'driver_line_deleted': lambda d, c: (marker(d + '/q1_compare.py', c), drop_line(d + '/Q1_MANIFEST2.sha256', 'q1_compare.py')),
    'objective_line_deleted': lambda d, c: drop_line(d + '/Q1_MANIFEST2.sha256', 'objective_Q1.txt'),
    'manifest2_duplicate': lambda d, c: dup_line(d + '/Q1_MANIFEST2.sha256', 'q1_compare.py'),
    'altered_reference': lambda d, c: marker(d + '/q1_ref_arith.py', c),
    'altered_checker': lambda d, c: marker(d + '/q1_check.py', c),
    'altered_salt': lambda d, c: open(d + '/Q1_SALT.txt', 'a').write('x'),
}
names = sorted(CASES)
for case in names:
    root = os.path.join(W, case, 'q1')
    os.makedirs(root)
    shutil.copy(os.path.join(SRC, 'contract.md'), root)
    shutil.copytree(os.path.join(SRC, 'opening'), os.path.join(root, 'opening'),
                    ignore=shutil.ignore_patterns('__pycache__'))
    d = os.path.join(root, 'opening')
    CASES[case](d, case)
    if VERIFIER:
        shutil.copy(VERIFIER, os.path.join(d, 'verify_opening.py'))
    r = subprocess.run([sys.executable, '-I', 'verify_opening.py'], cwd=d, capture_output=True, text=True, timeout=1800)
    lines = r.stdout.strip().splitlines()
    stopped = next((m.group(0) for m in map(re.compile(r'STOPPED after stage \d').search, lines) if m), 'not stopped')
    print('%-24s rc=%d  %-28s %-22s marker %s' % (case, r.returncode, lines[-1] if lines else '(no output)', stopped,
          'APPEARED' if os.path.exists(os.path.join(W, case + '.MARKER')) else 'absent'))
