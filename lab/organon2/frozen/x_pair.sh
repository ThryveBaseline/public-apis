#!/bin/bash
# Same-kind distance between the two runs of one world, from run 1's recorded experiments.
#   x_pair.sh <world id, e.g. x03> <agents dir> <server log dir> <results dir>
w=$1; agents=$2; logs=$3; res=$4
here=$(cd $(dirname $0) && pwd)
export OPENBLAS_NUM_THREADS=1 PYTHONHASHSEED=0 PYTHONPATH=$here
export TMPDIR=$res/tmp; mkdir -p $TMPDIR
mkdir -p $res/pair
timeout 1800 python3 -s -B $here/pairdist.py $agents/${w}_r1 $agents/${w}_r2 $logs/${w}_r1.log.episodes.json $res/manual/$w.json 0 \
  > $res/pair/$w.json 2> $res/pair/$w.err || echo '{"error": "pair failed"}' > $res/pair/$w.json
tail -n 1 $res/pair/$w.json
