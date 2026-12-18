#!/bin/bash
# ARC-06 run order (PREREG.md §8). Usage: SCRATCH=<dir outside the repo> bash run6.sh
# ARC-04b's TS models must be in ${SCRATCH}/arc04b/models and ARC-05's TX models in ${SCRATCH}/arc05/models
# (checked against MODELS.sha256).
set -u
echo 19 > /proc/self/autogroup 2>/dev/null
export OPENBLAS_NUM_THREADS=1
HERE=$(cd "$(dirname "$0")" && pwd); M=${SCRATCH:?}/arc06/models; G=${SCRATCH:?}/arc06/logs
B4=${SCRATCH}/arc04b/models; B5=${SCRATCH}/arc05/models
mkdir -p $M $G
cd $HERE && sha256sum -c FREEZE.sha256 >/dev/null || { echo FREEZE-FAIL; exit 1; }
(cd $SCRATCH && sha256sum -c $HERE/MODELS.sha256 >/dev/null) || { echo MODELS-FAIL; exit 1; }
train() { [ -f $M/$1_s$2.npz ] && return 0; python3 -s -B train6.py $M/$1_s$2.npz $2 4000 $1 > $G/$1_s$2.log 2>&1; echo "$(date -u +%FT%TZ) $1_s$2 exit $?"; }
for s in 0 1 2; do train TXR $s & train TXO $s & train TXRO $s & wait; done
S=""; for s in 0 1 2; do S="$S,TS_s$s=$B4/TS_s$s.npz,TX_s$s=$B5/TX_s$s.npz,TXR_s$s=$M/TXR_s$s.npz,TXO_s$s=$M/TXO_s$s.npz,TXRO_s$s=$M/TXRO_s$s.npz"; done
python3 -s -B eval6.py ${SCRATCH}/arc06/eval6.json ${S#,} > $G/eval6.log 2>&1; echo "$(date -u +%FT%TZ) eval exit $?"
python3 -s -B score6.py ${SCRATCH}/arc06/eval6.json
rm -rf __pycache__ ../arc05/__pycache__ ../arc04/__pycache__ ../arc04b/__pycache__ ../arc01/__pycache__
