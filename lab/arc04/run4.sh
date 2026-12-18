#!/bin/bash
# ARC-04 run order (PREREG.md §8). Usage: SCRATCH=<dir outside the repo> bash run4.sh
set -u
echo 19 > /proc/self/autogroup 2>/dev/null
export OPENBLAS_NUM_THREADS=1
HERE=$(cd "$(dirname "$0")" && pwd); M=${SCRATCH:?}/arc04/models; G=${SCRATCH:?}/arc04/logs; mkdir -p $M $G
cd $HERE && sha256sum -c FREEZE.sha256 >/dev/null || { echo FREEZE-FAIL; exit 1; }
train() { [ -f $M/$1.npz ] && return 0; python3 -s -B train4.py $M/$1.npz $2 $3 4000 $4 $5 $6 > $G/$1.log 2>&1; echo "$(date -u +%FT%TZ) $1 exit $?"; }
lane() { s=$1
  train G_s$s G $s 0.03 0.03 2000; train G0_s$s G $s 0 0 2000; train RT_s$s RT $s 0 0 0
  train R_s$s R $s 0 0 0; train T_s$s T $s 0 0 0; train P_s$s P $s 0 0 0; }
lane 0 & lane 1 & lane 2 &
wait
N=$(for a in P R T RT G G0; do for s in 0 1 2; do printf "%s_s%s," $a $s; done; done); N=${N%,}
python3 -s -B eval4.py ${SCRATCH}/arc04/eval4.json $M $N > $G/eval4.log 2>&1; echo "$(date -u +%FT%TZ) eval exit $?"
python3 -s -B score4.py ${SCRATCH}/arc04/eval4.json
rm -rf __pycache__ ../arc01/__pycache__
