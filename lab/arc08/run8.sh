#!/bin/bash
# ARC-08 run order (PREREG.md §8). Usage: SCRATCH=<dir outside the repo> bash run8.sh
# Reused models (checked against MODELS.sha256): ARC-04b's TS, ARC-05's TX, ARC-06's TXO.
set -u
echo 19 > /proc/self/autogroup 2>/dev/null
export OPENBLAS_NUM_THREADS=1
HERE=$(cd "$(dirname "$0")" && pwd); M=${SCRATCH:?}/arc08/models; G=${SCRATCH:?}/arc08/logs
mkdir -p $M $G
cd $HERE && sha256sum -c FREEZE.sha256 >/dev/null || { echo FREEZE-FAIL; exit 1; }
(cd $SCRATCH && sha256sum -c $HERE/MODELS.sha256 >/dev/null) || { echo MODELS-FAIL; exit 1; }
train() { [ -f $M/$1_s$2.npz ] && return 0; python3 -s -B train8.py $M/$1_s$2.npz $2 4000 $1 > $G/$1_s$2.log 2>&1; echo "$(date -u +%FT%TZ) $1_s$2 exit $?"; }
train LX0 0 & train LX0 1 & train LX0 2 & wait
train LXS 0 & train LXS 1 & train LXS 2 & wait
S=""; for s in 0 1 2; do S="$S,TS_s$s=${SCRATCH}/arc04b/models/TS_s$s.npz,TX_s$s=${SCRATCH}/arc05/models/TX_s$s.npz,TXO_s$s=${SCRATCH}/arc06/models/TXO_s$s.npz,LX0_s$s=$M/LX0_s$s.npz,LXS_s$s=$M/LXS_s$s.npz"; done
python3 -s -B eval8.py ${SCRATCH}/arc08/eval8.json ${S#,} > $G/eval8.log 2>&1; echo "$(date -u +%FT%TZ) eval exit $?"
python3 -s -B score8.py ${SCRATCH}/arc08/eval8.json
rm -rf __pycache__ ../arc06/__pycache__ ../arc05/__pycache__ ../arc04/__pycache__ ../arc04b/__pycache__ ../arc01/__pycache__
