#!/bin/bash
# ARC-18, the registered run. bash run18.sh <pool_one.csv> <pool_multi.csv> <data folder> <output folder> [resume]
# Checks the freeze lists, runs the planted check, fetches and runs every candidate of both parts through its harness,
# and runs the analysis. Each step writes a log; the script stops at the first step that fails. The data folder and the
# output folder must be empty or absent: every candidate is fetched by this run, and nothing stale is analysed.
# If the machine stopped the run: the same command with a fifth word, resume. It is refused unless the output folder
# was started with the same freeze list, pool files and data folder. The freeze lists are checked again, the planted
# check runs again, and a candidate whose result file the stopped run wrote whole and without a failure is read, not
# run again.
HERE="$(cd "$(dirname "$0")" && pwd)"; export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
[ -n "$1" ] && [ -n "$2" ] && [ -n "$3" ] && [ -n "$4" ] || { echo "usage: run18.sh <pool_one.csv> <pool_multi.csv> <data folder> <output folder> [resume]"; exit 2; }
[ -f "$1" ] && [ -f "$2" ] || { echo "a pool file is missing"; exit 2; }
P1="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; P2="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"; mkdir -p "$3" "$4" || exit 2; DATA="$(cd "$3" && pwd)"; O="$(cd "$4" && pwd)"
[ -z "$5" ] || [ "$5" = resume ] || { echo "the fifth word can only be resume"; exit 2; }
[ "$5" = resume ] || [ -z "$(ls -A "$DATA")" ] || { echo "the data folder is not empty"; exit 2; }
[ "$5" = resume ] || [ -z "$(ls -A "$O")" ] || { echo "the output folder is not empty"; exit 2; }
# what this run is: the freeze list, the two pool files and the data folder. A restart is refused where they differ.
ID="$(sha256sum < "$HERE/FREEZE.sha256"; sha256sum < "$P1"; sha256sum < "$P2"; printf %s "$DATA" | sha256sum)"
if [ "$5" = resume ]; then
  [ -f "$O/run_id.txt" ] && [ "$(cat "$O/run_id.txt")" = "$ID" ] || { echo "this output folder was not started with this freeze list, these pool files and this data folder"; exit 2; }
  for f in freeze_check planted_log one_log multi_log; do echo "--- start again (resume) $(date -u +%Y-%m-%dT%H:%M:%SZ) ---" >> "$O/$f.txt"; done
else
  echo "$ID" > "$O/run_id.txt"
fi
find "$DATA" -name "*.part" -delete
mkdir -p "$O/one" "$O/multi" "$DATA/one" "$DATA/multi" || exit 2
(cd "$HERE" && sha256sum -c FREEZE.sha256 >> "$O/freeze_check.txt" 2>&1) || { echo FREEZE-FAIL; exit 1; }
(cd "$HERE/../arc17" && sha256sum -c FREEZE.sha256 >> "$O/freeze_check.txt" 2>&1) || { echo FREEZE17-FAIL; exit 1; }
echo "start${5:+ again (resume)} $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$O/run_log.txt"
step() { name=$1; shift; t0=$(date +%s); "$@"; code=$?; echo "$name exit $code $(( $(date +%s) - t0 )) s" >> "$O/run_log.txt"; return $code; }
step planted nice -n 19 python3 -s -B "$HERE/planted18.py" "$O/planted.json" >> "$O/planted_log.txt" 2>&1 || { echo PLANTED-FAIL; exit 1; }
step one nice -n 19 python3 -s -B "$HERE/pool18.py" one "$P1" "$DATA/one" "$O/one" 4 >> "$O/one_log.txt" 2>&1 || { echo ONE-FAIL; exit 1; }
step multi nice -n 19 python3 -s -B "$HERE/pool18.py" multi "$P2" "$DATA/multi" "$O/multi" 4 >> "$O/multi_log.txt" 2>&1 || { echo MULTI-FAIL; exit 1; }
step analyse python3 -s -B "$HERE/analyse18.py" "$O" > "$O/analysis18.txt" 2>&1 || { echo ANALYSE-FAIL; exit 1; }
echo "end $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> "$O/run_log.txt"; echo DONE
