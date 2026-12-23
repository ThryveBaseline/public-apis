#!/bin/bash
# ARC-15 run order (PREREG.md section 9). Usage: SCRATCH=<dir outside the repo> bash run15.sh
# Nothing is trained and nothing outside this folder is read. The authors' files blind/author*.py, blind/AUTHORS.md and
# blind/cohorts.json must be listed in blind/BLIND.sha256.
# Each step's own exit status is printed. A failed build, analysis or score stops the run. A failed check does not
# stop it, but the run is marked and this script then exits 2: an exit status of 0 means every step and every
# check passed.
# ARC15_WORKERS (default 4) is the number of parts computed at once. Every part is seeded on its own, so the number
# does not change any output.
# For rehearsal only: ARC15_REHEARSAL=1 skips the hash lists, and ARC15_N, ARC15_SEEDS, ARC15_BLIND (a folder of
# made-up quantities, or - for none), ARC15_OUT and ARC15_ONLY override the registered length, seeds, authors' folder,
# output folder and list of streams. The registered run sets none of them.
set -u
echo 19 > /proc/self/autogroup 2>/dev/null
export OPENBLAS_NUM_THREADS=1 ARC15_WORKERS=${ARC15_WORKERS:-4}
HERE=$(cd "$(dirname "$0")" && pwd); O=${ARC15_OUT:-${SCRATCH:?}/arc15}; mkdir -p $O
N=${ARC15_N:-600}; SEEDS=${ARC15_SEEDS:-"1501 1502 1503 1504 1520 1540 1560 1580"}; BL=${ARC15_BLIND:-$HERE/blind}
if [ -n "${ARC15_REHEARSAL:-}" ]; then echo "REHEARSAL: not evidence"; else
  [ -z "${ARC15_N:-}${ARC15_SEEDS:-}${ARC15_BLIND:-}${ARC15_ONLY:-}" ] || { echo OVERRIDE-FAIL; exit 1; }
  (cd $HERE && sha256sum -c FREEZE.sha256 >/dev/null) || { echo FREEZE-FAIL; exit 1; }
  (cd $HERE/blind && sha256sum -c BLIND.sha256 >/dev/null && [ "$(ls | grep -v '^BLIND.sha256$' | sort | tr '\n' ' ')" = "$(cut -c67- BLIND.sha256 | sort | tr '\n' ' ')" ]) || { echo BLIND-FAIL; exit 1; }
fi
cd $HERE; BAD=0
step() { local name=$1 log=$2; shift 2; "$@" > $log 2>&1; local rc=$?; echo "$(date -u +%FT%TZ) $name exit $rc"; return $rc; }
step build $O/build15_log.txt nice -n 19 python3 -s -B build15.py $N $O $O/test15.npz $BL $SEEDS || exit 1
step check $O/check15_log.txt nice -n 19 python3 -s -B check15.py $O/test15.npz || { BAD=2; echo "CHECK-FAIL: this run is not evidence"; }
step analyse $O/analyse15_log.txt nice -n 19 python3 -s -B analyse15.py $O/test15.npz $BL $O/analysis15.json || exit 1
step score $O/score15.txt python3 -s -B score15.py $O/analysis15.json || exit 1
sha256sum $O/test15.npz | cut -c1-64 > $O/test15.sha256
rm -rf __pycache__ blind/__pycache__
exit $BAD
