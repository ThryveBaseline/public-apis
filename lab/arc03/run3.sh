#!/bin/bash
# ARC-03 run order (PREREG §6). Usage: SCRATCH=<dir outside the repo> bash run3.sh
set -u
echo 19 > /proc/self/autogroup 2>/dev/null
export OPENBLAS_NUM_THREADS=1
HERE=$(cd "$(dirname "$0")" && pwd); M=${SCRATCH:?}/arc03/models; G=${SCRATCH:?}/arc03/logs; mkdir -p $M $G
cd $HERE && sha256sum -c FREEZE.sha256 >/dev/null || { echo FREEZE-FAIL; exit 1; }
train() { [ -f $M/$1.npz ] && return 0; python3 -s -B train3.py $M/$1.npz $2 $3 4000 $4 3 1 > $G/$1.log 2>&1; echo "$(date -u +%FT%TZ) $1 exit $?"; }
lane() { for job in "$@"; do train $job; done; }
lane "G3_s0 gated 0 0.03" "R_s0 rec 0 0" "G3_s1 gated 1 0.03" "R_s1 rec 1 0" "G3_s2 gated 2 0.03" "R_s2 rec 2 0" &
lane "G0_s0 gated 0 0" "P_s0 plain 0 0" "G0_s1 gated 1 0" "P_s1 plain 1 0" "G0_s2 gated 2 0" "P_s2 plain 2 0" &
wait
python3 -s -B eval3.py ${SCRATCH}/arc03/eval3.json $M P_s0,P_s1,P_s2,R_s0,R_s1,R_s2,G0_s0,G0_s1,G0_s2,G3_s0,G3_s1,G3_s2 \
  > $G/eval3.log 2>&1; echo "$(date -u +%FT%TZ) eval exit $?"
rm -rf __pycache__ ../arc01/__pycache__
