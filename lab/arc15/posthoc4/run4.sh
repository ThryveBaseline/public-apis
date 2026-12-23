#!/bin/bash
# ARC-15 post-hoc 4 (not registered): every registered stream in the shared mode, arms INV and NULL, with the
# tool's random generator seeded apart from the stream's. See EXPECT.md.
#   bash run4.sh <predictions.npz of the registered run> [workers, default 2]
set -u
cd "$(dirname "$0")"
Z="$1"; W="${2:-2}"
[ "$(sha256sum "$Z" | cut -c1-64)" = "$(cut -c1-64 ../results/test15.sha256)" ] || { echo "not the registered predictions file"; exit 1; }
for a in NULL INV; do for s in INSIDE BROAD DIAL CONST PLANT1 PLANT2 PLANT3 NOISElo NOISEhi AMBIG1 AMBIG2 BLINDa BLINDb BLINDc BLINDd BLINDe BLINDf; do
  [ -s "posthoc4_${a}_${s}.txt" ] && grep -q "^RESULT" "posthoc4_${a}_${s}.txt" || echo "$a $s"
done; done | OPENBLAS_NUM_THREADS=1 xargs -P "$W" -L 1 sh -c 'nice -n 19 python3 -s -B posthoc4.py "$0" "$1" "$2" > "posthoc4_$1_$2.txt" 2> "posthoc4_$1_$2_err.txt"' "$Z"
find . -name "posthoc4_*_err.txt" -size 0 -delete
python3 -s -B sum4.py > posthoc4_summary.txt; cat posthoc4_summary.txt
