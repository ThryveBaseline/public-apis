#!/bin/bash
# ARC-10 run order (PREREG.md §8). Usage: SCRATCH=<dir outside the repo> bash run10.sh
# No training. Reused models are checked against MODELS.sha256 (paths relative to SCRATCH).
set -u
echo 19 > /proc/self/autogroup 2>/dev/null
export OPENBLAS_NUM_THREADS=1
HERE=$(cd "$(dirname "$0")" && pwd); O=${SCRATCH:?}/arc10; mkdir -p $O
cd $HERE && sha256sum -c FREEZE.sha256 >/dev/null || { echo FREEZE-FAIL; exit 1; }
(cd $SCRATCH && sha256sum -c $HERE/MODELS.sha256 >/dev/null) || { echo MODELS-FAIL; exit 1; }
python3 -s -B check10.py $O/check10.json > /dev/null; echo "$(date -u +%FT%TZ) check exit $?"
nice -n 19 python3 -s -B eval10.py $O/eval10.json $SCRATCH > $O/eval10_log.txt 2>&1; echo "$(date -u +%FT%TZ) eval exit $?"
python3 -s -B score10.py $O/eval10.json
rm -rf __pycache__ ../arc08/__pycache__ ../arc06/__pycache__ ../arc05/__pycache__ ../arc04/__pycache__ ../arc04b/__pycache__ ../arc01/__pycache__
