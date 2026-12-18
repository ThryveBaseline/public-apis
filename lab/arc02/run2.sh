#!/bin/bash
# ARC-02 run order (PREREG §6). Usage: SCRATCH=<dir outside the repo> bash run2.sh
# Trains two at a time at the lowest priority, then evaluates. Models and logs go under $SCRATCH/arc02.
set -u
echo 19 > /proc/self/autogroup 2>/dev/null
export OPENBLAS_NUM_THREADS=1
HERE=$(cd "$(dirname "$0")" && pwd); M=${SCRATCH:?}/arc02/models; G=${SCRATCH:?}/arc02/logs; mkdir -p $M $G
cd $HERE && sha256sum -c FREEZE.sha256 >/dev/null || { echo FREEZE-FAIL; exit 1; }
train() { [ -f $M/$1.npz ] && return 0; python3 -s -B train2.py $M/$1.npz $2 64 4 $3 4000 $4 $5 > $G/$1.log 2>&1; echo "$(date -u +%FT%TZ) $1 exit $?"; }
lane() { for job in "$@"; do train $job; done; }
lane "S4_s0 same 0 3 1" "R21_s0 rec 0 2 1" "R40_s1 rec 1 4 0" "S4_s2 same 2 3 1" "R21_s2 rec 2 2 1" &
lane "R40_s0 rec 0 4 0" "S4_s1 same 1 3 1" "R21_s1 rec 1 2 1" "R40_s2 rec 2 4 0" &
wait
python3 -s -B eval2.py ${SCRATCH}/arc02/eval2.json $M:S4_s0,S4_s1,S4_s2,R40_s0,R40_s1,R40_s2,R21_s0,R21_s1,R21_s2 \
  ${ARC01_MODELS:?}:P4_s0,P4_s1,P4_s2,R4_s0,R4_s1,R4_s2 > $G/eval2.log 2>&1; echo "$(date -u +%FT%TZ) eval exit $?"
rm -rf __pycache__ ../arc01/__pycache__
