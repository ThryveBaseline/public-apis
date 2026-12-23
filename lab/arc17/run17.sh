#!/bin/bash
# ARC-17, the registered run. bash run17.sh <pool.csv> <data folder> <output folder>
# Checks the freeze list, fetches and runs every candidate dataset through the harness, runs the six synthetic streams
# and the analysis. Each step writes a log; the script stops at the first step that fails. The data folder and the
# output folder must be empty or absent: every candidate is fetched by this run, and nothing stale is analysed.
HERE="$(cd "$(dirname "$0")" && pwd)"; export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
[ -n "$1" ] && [ -n "$2" ] && [ -n "$3" ] || { echo "usage: run17.sh <pool.csv> <data folder> <output folder>"; exit 2; }
[ -f "$1" ] || { echo "no pool file"; exit 2; }
POOL="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; mkdir -p "$2" "$3" || exit 2; DATA="$(cd "$2" && pwd)"; O="$(cd "$3" && pwd)"
[ -z "$(ls -A "$DATA")" ] || { echo "the data folder is not empty"; exit 2; }
[ -z "$(ls -A "$O")" ] || { echo "the output folder is not empty"; exit 2; }
mkdir -p "$O/syn" || exit 2
(cd "$HERE" && sha256sum -c FREEZE.sha256 > "$O/freeze_check.txt" 2>&1) || { echo FREEZE-FAIL; exit 1; }
(cd "$HERE/../arc16" && sha256sum -c FREEZE.sha256 >> "$O/freeze_check.txt" 2>&1) || { echo FREEZE16-FAIL; exit 1; }
echo "start $(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$O/run_log.txt"
step() { name=$1; shift; t0=$(date +%s); "$@"; code=$?; echo "$name exit $code $(( $(date +%s) - t0 )) s" >> "$O/run_log.txt"; return $code; }
step pool nice -n 19 python3 -s -B "$HERE/pool17.py" "$POOL" "$DATA" "$O" 4 > "$O/pool_log.txt" 2>&1 || { echo POOL-FAIL; exit 1; }
pids=""; names=""
for st in "COVER spread" "COVERlo spread" "SINGLE shared" "BEYOND spread" "BLINDa spread" "BLINDe spread"; do
  set -- $st
  ( t0=$(date +%s); nice -n 19 python3 -s -B "$HERE/syn17.py" $1 $2 400 "$O/syn/$1_$2.json" 1771 1780 1800 > "$O/syn/$1_$2_log.txt" 2>&1; code=$?
    echo "syn $1 $2 exit $code $(( $(date +%s) - t0 )) s" >> "$O/run_log.txt"; exit $code ) &
  pids="$pids $!"
  while [ "$(jobs -rp | wc -l)" -ge 4 ]; do sleep 5; done
done
fail=0; for p in $pids; do wait $p || fail=1; done
[ $fail -eq 0 ] || { echo SYN-FAIL; exit 1; }
step analyse python3 -s -B "$HERE/analyse17.py" "$O" > "$O/analysis17.txt" 2>&1 || { echo ANALYSE-FAIL; exit 1; }
echo "end $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$O/run_log.txt"; echo DONE
