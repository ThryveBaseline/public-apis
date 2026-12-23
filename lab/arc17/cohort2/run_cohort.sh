#!/bin/bash
# ARC-17, the late outside cohort: the frozen harness and analysis on this folder's pool.csv. No synthetic step (the
# synthetic world does not depend on the datasets). bash run_cohort.sh <data folder> <output folder>, both empty or absent.
HERE="$(cd "$(dirname "$0")" && pwd)"; A="$(dirname "$HERE")"; export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
[ -n "$1" ] && [ -n "$2" ] || { echo "usage: run_cohort.sh <data folder> <output folder>"; exit 2; }
mkdir -p "$1" "$2" || exit 2; DATA="$(cd "$1" && pwd)"; O="$(cd "$2" && pwd)"
[ -z "$(ls -A "$DATA")" ] || { echo "the data folder is not empty"; exit 2; }
[ -z "$(ls -A "$O")" ] || { echo "the output folder is not empty"; exit 2; }
(cd "$A" && sha256sum -c FREEZE.sha256 > "$O/freeze_check.txt" 2>&1) || { echo FREEZE-FAIL; exit 1; }
echo "start $(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$O/run_log.txt"
t0=$(date +%s); nice -n 19 python3 -s -B "$A/pool17.py" "$HERE/pool.csv" "$DATA" "$O" 2 > "$O/pool_log.txt" 2>&1; code=$?
echo "pool exit $code $(( $(date +%s) - t0 )) s" >> "$O/run_log.txt"; [ $code -eq 0 ] || { echo POOL-FAIL; exit 1; }
python3 -s -B "$A/analyse17.py" "$O" > "$O/analysis17.txt" 2>&1; code=$?
echo "analyse exit $code" >> "$O/run_log.txt"; [ $code -eq 0 ] || { echo ANALYSE-FAIL; exit 1; }
echo "end $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$O/run_log.txt"; echo DONE
