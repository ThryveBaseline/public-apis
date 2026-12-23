#!/bin/bash
# ARC-16 run order (PREREG.md section 9). Usage: SCRATCH=<dir outside the repo> bash run16.sh
# Nothing is trained and nothing outside this folder and ../arc15 is read. The authors' files blind/author*.py,
# blind/AUTHORS.md and blind/cohorts.json must be listed in blind/BLIND.sha256. The class table results/classes.json was
# made from the formulas before the freeze and is listed in FREEZE.sha256; it is made again here and must come out the same.
# Each step's own exit status is printed. A failed build, analysis or score stops the run. A failed check does not
# stop it, but the run is marked and this script then exits 2: an exit status of 0 means every step and every
# check passed.
# ARC16_WORKERS (default 4) is the number of parts computed at once. Every part is seeded on its own, so the number
# does not change any output. A part that is already in the scratch folder is not computed again: if the machine stops,
# the same command resumes the run.
# For rehearsal only: ARC16_REHEARSAL=1 skips the hash lists, and ARC16_N, ARC16_SEEDS, ARC16_BLIND (a folder of
# made-up quantities, or - for none), ARC16_OUT and ARC16_ONLY override the registered length, seeds, authors' folder,
# output folder and list of streams. The registered run sets none of them.
set -u
echo 19 > /proc/self/autogroup 2>/dev/null
export OPENBLAS_NUM_THREADS=1 ARC16_WORKERS=${ARC16_WORKERS:-4}
HERE=$(cd "$(dirname "$0")" && pwd); O=${ARC16_OUT:-${SCRATCH:?}/arc16}; mkdir -p $O
N=${ARC16_N:-600}; SEEDS=${ARC16_SEEDS:-"1651 1660 1680"}; BL=${ARC16_BLIND:-$HERE/blind}
if [ -n "${ARC16_REHEARSAL:-}" ]; then echo "REHEARSAL: not evidence"; else
  [ -z "${ARC16_N:-}${ARC16_SEEDS:-}${ARC16_BLIND:-}${ARC16_ONLY:-}" ] || { echo OVERRIDE-FAIL; exit 1; }
  (cd $HERE && sha256sum -c FREEZE.sha256 >/dev/null) || { echo FREEZE-FAIL; exit 1; }
  (cd $HERE/blind && sha256sum -c BLIND.sha256 >/dev/null && [ "$(ls | grep -v '^BLIND.sha256$' | sort | tr '\n' ' ')" = "$(cut -c67- BLIND.sha256 | sort | tr '\n' ' ')" ]) || { echo BLIND-FAIL; exit 1; }
fi
cd $HERE; BAD=0
step() { local name=$1 log=$2; shift 2; "$@" > $log 2>&1; local rc=$?; echo "$(date -u +%FT%TZ) $name exit $rc"; return $rc; }
step classes $O/classes16_log.txt nice -n 19 python3 -s -B classes16.py $N $BL $SEEDS $O/classes.json || exit 1
if [ -z "${ARC16_REHEARSAL:-}" ]; then cmp -s $O/classes.json results/classes.json || { BAD=2; echo "CLASSES-FAIL: the class table is not the frozen one; this run is not evidence"; }; fi
step build $O/build16_log.txt nice -n 19 python3 -s -B build16.py $N $O $O/test16.npz $BL $SEEDS || exit 1
step check $O/check16_log.txt nice -n 19 python3 -s -B check16.py $O/test16.npz $BL || { BAD=2; echo "CHECK-FAIL: this run is not evidence"; }
step analyse $O/analyse16_log.txt nice -n 19 python3 -s -B analyse16.py $O/test16.npz $BL $O/classes.json $O/analysis16.json || exit 1
step score $O/score16.txt python3 -s -B score16.py $O/analysis16.json || exit 1
sha256sum $O/test16.npz | cut -c1-64 > $O/test16.sha256
rm -rf __pycache__ blind/__pycache__ ../arc15/__pycache__
exit $BAD
