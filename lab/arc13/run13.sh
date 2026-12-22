#!/bin/bash
# ARC-13 run order (PREREG.md section 9). Usage: SCRATCH=<dir outside the repo> bash run13.sh
# No training. Reused models are checked against ../arc10/MODELS.sha256 (paths relative to SCRATCH).
# The new authors' files blind2/author*.py must be listed in blind2/BLIND2.sha256 (committed after FREEZE, before this run).
# Each step's own exit status is printed (stored before the date is taken) and a failed build, analysis or score stops the run.
# For rehearsal only: ARC13_N, ARC13_SEEDS, ARC13_BLIND2 (a folder of made-up rules) and ARC13_OUT override the
# registered length, seeds, authors' folder and output folder. The registered run sets none of them.
set -u
echo 19 > /proc/self/autogroup 2>/dev/null
export OPENBLAS_NUM_THREADS=1
HERE=$(cd "$(dirname "$0")" && pwd); O=${ARC13_OUT:-${SCRATCH:?}/arc13}; mkdir -p $O
N=${ARC13_N:-2000}; SEEDS=${ARC13_SEEDS:-"8021 8051 8071 8093 8105 8106 8107 8120"}; B2=${ARC13_BLIND2:-$HERE/blind2}
cd $HERE && sha256sum -c FREEZE.sha256 >/dev/null || { echo FREEZE-FAIL; exit 1; }
(cd $HERE/../arc12 && sha256sum -c FREEZE.sha256 >/dev/null && cd blind && sha256sum -c BLIND.sha256 >/dev/null) || { echo ARC12-FAIL; exit 1; }
[ -n "${ARC13_BLIND2:-}" ] || (cd $HERE/blind2 && sha256sum -c BLIND2.sha256 >/dev/null) || { echo BLIND2-FAIL; exit 1; }
(cd $SCRATCH && sha256sum -c $HERE/../arc10/MODELS.sha256 >/dev/null) || { echo MODELS-FAIL; exit 1; }
step() { local name=$1 log=$2; shift 2; "$@" > $log 2>&1; local rc=$?; echo "$(date -u +%FT%TZ) $name exit $rc"; return $rc; }
step build $O/build13_log.txt nice -n 19 python3 -s -B build13.py $N $SCRATCH $O/test13.npz ../arc12/blind.py $B2 $SEEDS || exit 1
step check $O/check13_log.txt nice -n 19 python3 -s -B check13.py $O/test13.npz $N $SCRATCH ../arc12/blind.py $B2 $SEEDS || echo "CHECK-FAIL: this run is not evidence"
step analyse $O/analyse13_log.txt nice -n 19 python3 -s -B analyse13.py $O/test13.npz $O/analysis13.json $O/positions13.npz || exit 1
step score $O/score13.txt python3 -s -B score13.py $O/analysis13.json || exit 1
sha256sum $O/test13.npz | cut -c1-64 > $O/test13.sha256
rm -rf __pycache__ ../arc12/__pycache__ ../arc12/blind/__pycache__ blind2/__pycache__ ../ctrl/__pycache__ ../arc11/__pycache__ ../arc10/__pycache__ ../arc08/__pycache__ ../arc06/__pycache__ ../arc05/__pycache__ ../arc04/__pycache__ ../arc04b/__pycache__ ../arc01/__pycache__
