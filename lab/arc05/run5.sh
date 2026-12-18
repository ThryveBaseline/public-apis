#!/bin/bash
# ARC-05 run order (PREREG.md §8). Usage: SCRATCH=<dir outside the repo> bash run5.sh
# ARC-04b's TS models must be in ${SCRATCH}/arc04b/models (checked against TS_MODELS.sha256).
set -u
echo 19 > /proc/self/autogroup 2>/dev/null
export OPENBLAS_NUM_THREADS=1
HERE=$(cd "$(dirname "$0")" && pwd); M=${SCRATCH:?}/arc05/models; G=${SCRATCH:?}/arc05/logs; B=${SCRATCH}/arc04b/models
mkdir -p $M $G
cd $HERE && sha256sum -c FREEZE.sha256 >/dev/null || { echo FREEZE-FAIL; exit 1; }
(cd $B && sha256sum -c $HERE/TS_MODELS.sha256 >/dev/null) || { echo TS-MODELS-FAIL; exit 1; }
train() { [ -f $M/TX_s$1.npz ] && return 0; python3 -s -B train5.py $M/TX_s$1.npz $1 4000 > $G/TX_s$1.log 2>&1; echo "$(date -u +%FT%TZ) TX_s$1 exit $?"; }
train 0 & train 1 & train 2 &
wait
S=""; for s in 0 1 2; do S="$S,TS_s$s=$B/TS_s$s.npz,TX_s$s=$M/TX_s$s.npz,TS+repair_s$s=$B/TS_s$s.npz"; done
python3 -s -B eval5.py ${SCRATCH}/arc05/eval5.json ${S#,} > $G/eval5.log 2>&1; echo "$(date -u +%FT%TZ) eval exit $?"
python3 -s -B score5.py ${SCRATCH}/arc05/eval5.json
rm -rf __pycache__ ../arc04/__pycache__ ../arc04b/__pycache__ ../arc01/__pycache__
