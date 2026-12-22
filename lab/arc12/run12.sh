#!/bin/bash
# ARC-12 run order (PREREG.md section 9). Usage: SCRATCH=<dir outside the repo> bash run12.sh
# No training. Reused models are checked against ../arc10/MODELS.sha256 (paths relative to SCRATCH).
# The authors' files blind/author*.py must be listed in blind/BLIND.sha256 (committed after FREEZE, before this run).
set -u
echo 19 > /proc/self/autogroup 2>/dev/null
export OPENBLAS_NUM_THREADS=1
HERE=$(cd "$(dirname "$0")" && pwd); O=${SCRATCH:?}/arc12; mkdir -p $O
cd $HERE && sha256sum -c FREEZE.sha256 >/dev/null || { echo FREEZE-FAIL; exit 1; }
(cd $HERE/blind && sha256sum -c BLIND.sha256 >/dev/null) || { echo BLIND-FAIL; exit 1; }
(cd $SCRATCH && sha256sum -c $HERE/../arc10/MODELS.sha256 >/dev/null) || { echo MODELS-FAIL; exit 1; }
python3 -s -B blind.py > $O/blind12_log.txt 2>&1; echo "$(date -u +%FT%TZ) vetting exit $?"
python3 -s -B reach12.py $O/reach12.json blind.py > $O/reach12_log.txt 2>&1; echo "$(date -u +%FT%TZ) reach exit $?"
nice -n 19 python3 -s -B build12.py 6021 6051 6071 6093 6105 6106 6107 6120 2000 $SCRATCH $O/test12.npz blind.py > $O/build12_log.txt 2>&1; echo "$(date -u +%FT%TZ) build exit $?"
nice -n 19 python3 -s -B check12.py $O/test12.npz $O/reach12.json > $O/check12_log.txt 2>&1; echo "$(date -u +%FT%TZ) check exit $?"
nice -n 19 python3 -s -B analyse12.py $O/test12.npz $O/analysis12.json $O/positions12.npz > $O/analyse12_log.txt 2>&1; echo "$(date -u +%FT%TZ) analyse exit $?"
python3 -s -B score12.py $O/analysis12.json $O/reach12.json > $O/score12.txt; echo "$(date -u +%FT%TZ) score exit $?"
sha256sum $O/test12.npz | cut -c1-64 > $O/test12.sha256
rm -rf __pycache__ ../ctrl/__pycache__ ../arc11/__pycache__ ../arc10/__pycache__ ../arc08/__pycache__ ../arc06/__pycache__ ../arc05/__pycache__ ../arc04/__pycache__ ../arc04b/__pycache__ ../arc01/__pycache__ blind/__pycache__
