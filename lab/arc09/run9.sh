#!/bin/bash
# ARC-09 run order (PREREG.md §8). Usage: SCRATCH=<dir outside the repo> bash run9.sh
# Reused models (checked against MODELS.sha256): ARC-04's P, ARC-05's TX, ARC-06's TXO.
set -u
echo 19 > /proc/self/autogroup 2>/dev/null
export OPENBLAS_NUM_THREADS=1
HERE=$(cd "$(dirname "$0")" && pwd); M=${SCRATCH:?}/arc09/models; G=${SCRATCH:?}/arc09/logs
mkdir -p $M $G
cd $HERE && sha256sum -c FREEZE.sha256 >/dev/null || { echo FREEZE-FAIL; exit 1; }
(cd $SCRATCH && sha256sum -c $HERE/MODELS.sha256 >/dev/null) || { echo MODELS-FAIL; exit 1; }
train() { [ -f $M/$1_s$2.npz ] && return 0; python3 -s -B train9.py $M/$1_s$2.npz $2 4000 $1 > $G/$1_s$2.log 2>&1; echo "$(date -u +%FT%TZ) $1_s$2 exit $?"; }
train S 0 & train S 1 & train S 2 & wait
train SO 0 & train SO 1 & train SO 2 & wait
S=""; for s in 0 1 2; do S="$S,P64_s$s=${SCRATCH}/arc04/models/P_s$s.npz,TX_s$s=${SCRATCH}/arc05/models/TX_s$s.npz,TXO_s$s=${SCRATCH}/arc06/models/TXO_s$s.npz,S_s$s=$M/S_s$s.npz,SO_s$s=$M/SO_s$s.npz"; done
python3 -s -B eval9.py ${SCRATCH}/arc09/eval9.json ${S#,} > $G/eval9.log 2>&1; echo "$(date -u +%FT%TZ) eval exit $?"
python3 -s -B score9.py ${SCRATCH}/arc09/eval9.json
rm -rf __pycache__ ../arc08/__pycache__ ../arc06/__pycache__ ../arc05/__pycache__ ../arc04/__pycache__ ../arc04b/__pycache__ ../arc01/__pycache__
