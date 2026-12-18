#!/bin/bash
# ARC-03b run order (PREREG Addendum B). Usage: SCRATCH=<dir outside the repo> bash run3b.sh
set -u
echo 19 > /proc/self/autogroup 2>/dev/null
export OPENBLAS_NUM_THREADS=1
HERE=$(cd "$(dirname "$0")" && pwd); M=${SCRATCH:?}/arc03/models; G=${SCRATCH:?}/arc03/logs; mkdir -p $M $G
cd $HERE && sha256sum -c FREEZE.sha256 >/dev/null || { echo FREEZE-FAIL; exit 1; }
train() { [ -f $M/$1.npz ] && return 0; python3 -s -B train3b.py $M/$1.npz $2 4000 $3 2000 3 1 > $G/$1.log 2>&1; echo "$(date -u +%FT%TZ) $1 exit $?"; }
lane() { for job in "$@"; do train $job; done; }
lane "W3_s0 0 0.03" "W0_s1 1 0" "W3_s2 2 0.03" &
lane "W0_s0 0 0" "W3_s1 1 0.03" "W0_s2 2 0" &
wait
python3 -s -B eval3.py ${SCRATCH}/arc03/eval3b.json $M W0_s0,W0_s1,W0_s2,W3_s0,W3_s1,W3_s2 > $G/eval3b.log 2>&1; echo "$(date -u +%FT%TZ) eval exit $?"
python3 -s -B score3b.py ${SCRATCH}/arc03/eval3b.json results/eval3.json
rm -rf __pycache__ ../arc01/__pycache__
