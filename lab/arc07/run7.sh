#!/bin/bash
# ARC-07 run order (PREREG.md §7). Usage: SCRATCH=<dir outside the repo> bash run7.sh
# Reused models: ARC-04's P in ${SCRATCH}/arc04/models, ARC-05's TX in ${SCRATCH}/arc05/models, ARC-06's TXO in
# ${SCRATCH}/arc06/models (checked against MODELS.sha256).
set -u
echo 19 > /proc/self/autogroup 2>/dev/null
export OPENBLAS_NUM_THREADS=1
HERE=$(cd "$(dirname "$0")" && pwd); M=${SCRATCH:?}/arc07/models; G=${SCRATCH:?}/arc07/logs
mkdir -p $M $G
cd $HERE && sha256sum -c FREEZE.sha256 >/dev/null || { echo FREEZE-FAIL; exit 1; }
(cd $SCRATCH && sha256sum -c $HERE/MODELS.sha256 >/dev/null) || { echo MODELS-FAIL; exit 1; }
train() { [ -f $M/$1_s$2.npz ] && return 0; python3 -s -B train7.py $M/$1_s$2.npz $2 4000 $1 > $G/$1_s$2.log 2>&1; echo "$(date -u +%FT%TZ) $1_s$2 exit $?"; }
for a in P256 P256G; do train $a 0 & train $a 1 & train $a 2 & wait; done
S=""; for s in 0 1 2; do S="$S,P64_s$s=${SCRATCH}/arc04/models/P_s$s.npz,TX_s$s=${SCRATCH}/arc05/models/TX_s$s.npz,TXO_s$s=${SCRATCH}/arc06/models/TXO_s$s.npz,P256_s$s=$M/P256_s$s.npz,P256G_s$s=$M/P256G_s$s.npz"; done
python3 -s -B eval7.py ${SCRATCH}/arc07/eval7.json ${S#,} > $G/eval7.log 2>&1; echo "$(date -u +%FT%TZ) eval exit $?"
python3 -s -B score7.py ${SCRATCH}/arc07/eval7.json
rm -rf __pycache__ ../arc06/__pycache__ ../arc05/__pycache__ ../arc04/__pycache__ ../arc04b/__pycache__ ../arc01/__pycache__
