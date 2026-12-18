#!/bin/bash
# ARC-04b run order (PREREG.md §8). Usage: SCRATCH=<dir outside the repo> bash run4b.sh
set -u
echo 19 > /proc/self/autogroup 2>/dev/null
export OPENBLAS_NUM_THREADS=1
HERE=$(cd "$(dirname "$0")" && pwd); M=${SCRATCH:?}/arc04b/models; G=${SCRATCH:?}/arc04b/logs; mkdir -p $M $G
cd $HERE && sha256sum -c FREEZE.sha256 >/dev/null || { echo FREEZE-FAIL; exit 1; }
train() { [ -f $M/$1.npz ] && return 0; python3 -s -B train4b.py $M/$1.npz $2 $3 4000 $4 $5 $6 > $G/$1.log 2>&1; echo "$(date -u +%FT%TZ) $1 exit $?"; }
lane() { s=$1
  train GS_s$s GS $s 0.03 0.03 2000; train GF_s$s GF $s 0.03 0.03 2000; train GS0_s$s GS $s 0 0 2000
  train TS_s$s TS $s 0 0 0
  python3 -s -B eval4b.py ${SCRATCH}/arc04b/eval4b_s$s.json $M GS_s$s,GF_s$s,GS0_s$s,TS_s$s > $G/eval4b_s$s.log 2>&1
  echo "$(date -u +%FT%TZ) eval s$s exit $?"; }
lane 0 & lane 1 & lane 2 &
wait
python3 -s -B score4b.py ${SCRATCH}/arc04b/eval4b_s0.json,${SCRATCH}/arc04b/eval4b_s1.json,${SCRATCH}/arc04b/eval4b_s2.json ../arc04/results/eval4.json
rm -rf __pycache__ ../arc04/__pycache__ ../arc01/__pycache__
