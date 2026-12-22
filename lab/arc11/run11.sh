#!/bin/bash
# ARC-11 run order (PREREG.md section 8). Usage: SCRATCH=<dir outside the repo> bash run11.sh
# No training. Reused models are checked against ../arc10/MODELS.sha256 (paths relative to SCRATCH).
set -u
echo 19 > /proc/self/autogroup 2>/dev/null
export OPENBLAS_NUM_THREADS=1
HERE=$(cd "$(dirname "$0")" && pwd); O=${SCRATCH:?}/arc11; mkdir -p $O
cd $HERE && sha256sum -c FREEZE.sha256 >/dev/null || { echo FREEZE-FAIL; exit 1; }
(cd $SCRATCH && sha256sum -c $HERE/../arc10/MODELS.sha256 >/dev/null) || { echo MODELS-FAIL; exit 1; }
python3 -s -B ../ctrl/test_controller.py > $O/test_controller_log.txt 2>&1; echo "$(date -u +%FT%TZ) controller checks exit $?"
nice -n 19 python3 -s -B build11.py 4021 4051 4071 4081 4093 $SCRATCH $O/test11.npz > $O/build11_log.txt 2>&1; echo "$(date -u +%FT%TZ) build exit $?"
nice -n 19 python3 -s -B check11.py $O/test11.npz > $O/check11_log.txt 2>&1; echo "$(date -u +%FT%TZ) check exit $?"
nice -n 19 python3 -s -B analyse11.py $O/test11.npz $O/analysis11.json $O/positions11.npz > $O/analyse11_log.txt 2>&1; echo "$(date -u +%FT%TZ) analyse exit $?"
python3 -s -B score11.py $O/analysis11.json > $O/score11.txt; echo "$(date -u +%FT%TZ) score exit $?"
sha256sum $O/test11.npz | cut -c1-64 > $O/test11.sha256
rm -rf __pycache__ ../ctrl/__pycache__ ../arc10/__pycache__ ../arc08/__pycache__ ../arc06/__pycache__ ../arc05/__pycache__ ../arc04/__pycache__ ../arc04b/__pycache__ ../arc01/__pycache__
