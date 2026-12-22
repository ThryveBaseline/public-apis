#!/bin/bash
# ARC-14 run order (PREREG.md section 9). Usage: SCRATCH=<dir outside the repo> bash run14.sh
# No training. Reused models are checked against ../arc10/MODELS.sha256 (paths relative to SCRATCH).
# The new authors' files blind3/author*.py must be listed in blind3/BLIND3.sha256 (committed after FREEZE, before this run).
# Each step's own exit status is printed. A failed build, analysis or score stops the run. A failed check does not
# stop it, but the run is marked and this script then exits 2: an exit status of 0 means every step and every
# check passed.
# For rehearsal only: ARC14_REHEARSAL=1 skips the hash lists of this folder, and ARC14_N, ARC14_SEEDS, ARC14_BLIND3
# (a folder of made-up rules), ARC14_OUT and ARC14_KW override the registered length, seeds, authors' folder,
# output folder and tool options. The registered run sets none of them.
set -u
echo 19 > /proc/self/autogroup 2>/dev/null
export OPENBLAS_NUM_THREADS=1
HERE=$(cd "$(dirname "$0")" && pwd); LAB=${ARC14_LAB:-$HERE/..}; O=${ARC14_OUT:-${SCRATCH:?}/arc14}; mkdir -p $O
N=${ARC14_N:-2000}; SEEDS=${ARC14_SEEDS:-"10021 10051 10071 10093 10105 10120 10133"}; B3=${ARC14_BLIND3:-$HERE/blind3}
export ARC14_ARC13=$LAB/arc13 ARC14_ARC12=$LAB/arc12
if [ -n "${ARC14_REHEARSAL:-}" ]; then echo "REHEARSAL: not evidence"; else
  [ -z "${ARC14_N:-}${ARC14_SEEDS:-}${ARC14_BLIND3:-}${ARC14_KW:-}${ARC14_LAB:-}" ] || { echo OVERRIDE-FAIL; exit 1; }
  (cd $HERE && sha256sum -c FREEZE.sha256 >/dev/null) || { echo FREEZE-FAIL; exit 1; }
  (cd $HERE/blind3 && sha256sum -c BLIND3.sha256 >/dev/null) || { echo BLIND3-FAIL; exit 1; }
fi
(cd $LAB/arc13 && sha256sum -c FREEZE.sha256 >/dev/null && cd blind2 && sha256sum -c BLIND2.sha256 >/dev/null) || { echo ARC13-FAIL; exit 1; }
(cd $LAB/arc12 && sha256sum -c FREEZE.sha256 >/dev/null && cd blind && sha256sum -c BLIND.sha256 >/dev/null) || { echo ARC12-FAIL; exit 1; }
(cd $SCRATCH && sha256sum -c $LAB/arc10/MODELS.sha256 >/dev/null) || { echo MODELS-FAIL; exit 1; }
cd $HERE; BAD=0
step() { local name=$1 log=$2; shift 2; "$@" > $log 2>&1; local rc=$?; echo "$(date -u +%FT%TZ) $name exit $rc"; return $rc; }
step build $O/build14_log.txt nice -n 19 python3 -s -B build14.py $N $SCRATCH $O/test14.npz $LAB/arc12/blind.py $LAB/arc13/blind2 $B3 $SEEDS || exit 1
step check $O/check14_log.txt nice -n 19 python3 -s -B check14.py $O/test14.npz $N ${SEEDS%% *} $LAB/arc12/blind.py || { BAD=2; echo "CHECK-FAIL: this run is not evidence"; }
step analyse $O/analyse14_log.txt nice -n 19 python3 -s -B analyse14.py $O/test14.npz $O/analysis14.json || exit 1
step score $O/score14.txt python3 -s -B score14.py $O/analysis14.json || exit 1
sha256sum $O/test14.npz | cut -c1-64 > $O/test14.sha256
rm -rf __pycache__ blind3/__pycache__ $LAB/arc*/__pycache__ $LAB/arc12/blind/__pycache__ $LAB/arc13/blind2/__pycache__ $LAB/ctrl/__pycache__
exit $BAD
