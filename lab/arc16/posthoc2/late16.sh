#!/bin/bash
# ARC-16 post-hoc 2: the frozen tool on four quantities that arrived after the freeze. Usage: SCRATCH=<dir outside the repo> bash late16.sh
# Not registered. Runs the frozen programs of ../ (FREEZE.sha256 is verified first and again at the end) on one new
# stream made of the four quantities in blind/author1.py, with a stream seed no run has used (1690). The frozen
# check16.py is not run: its checks read the lab's streams, which are not built here.
# Steps: (the class table classes_late.json was made first, from the formulas alone, with the same command as below,
# and must come out the same) -> build (every arm, both window modes) -> analyse -> score -> late16.py.
set -u
echo 19 > /proc/self/autogroup 2>/dev/null
export OPENBLAS_NUM_THREADS=1 ARC16_WORKERS=${ARC16_WORKERS:-4} ARC16_ONLY=BLINDa
HERE=$(cd "$(dirname "$0")" && pwd); A=$(cd "$HERE/.." && pwd); O=${SCRATCH:?}/arc16late; mkdir -p $O
N=600; SEEDS="1651 1660 1690"; BL=$HERE/blind
(cd $A && sha256sum -c FREEZE.sha256 >/dev/null) || { echo FREEZE-FAIL; exit 1; }
cd $A
step() { local name=$1 log=$2; shift 2; "$@" > $log 2>&1; local rc=$?; echo "$(date -u +%FT%TZ) $name exit $rc"; return $rc; }
step classes $O/classes16_log.txt nice -n 19 python3 -s -B classes16.py $N $BL $SEEDS $O/classes.json || exit 1
cmp -s $O/classes.json $HERE/classes_late.json || { echo "CLASSES-FAIL: the class table is not the committed one"; exit 1; }
step build $O/build16_log.txt nice -n 19 python3 -s -B build16.py $N $O $O/test16.npz $BL $SEEDS || exit 1
step analyse $O/analyse16_log.txt nice -n 19 python3 -s -B analyse16.py $O/test16.npz $BL $O/classes.json $O/analysis16.json || exit 1
step score $O/score16.txt python3 -s -B score16.py $O/analysis16.json || exit 1
step late $O/late16.txt python3 -s -B $HERE/late16.py $O/analysis16.json BLINDa || exit 1
sha256sum $O/test16.npz | cut -c1-64 > $O/test16.sha256
(cd $A && sha256sum -c FREEZE.sha256 >/dev/null) || { echo FREEZE-FAIL; exit 1; }
rm -rf __pycache__ blind/__pycache__ ../arc15/__pycache__ $HERE/__pycache__ $HERE/blind/__pycache__
exit 0
