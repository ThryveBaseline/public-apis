#!/bin/bash
# Score one second-pass delivery with the registered scoring.
#   x_post2.sh <run id with arm, e.g. x03_r1_z> <worlds dir> <agents dir> <server log dir> <results dir>
run=$1; worlds=$2; agents=$3; logs=$4; res=$5
here=$(cd $(dirname $0) && pwd)
w=${run%%_*}
export OPENBLAS_NUM_THREADS=1 PYTHONHASHSEED=0
mkdir -p $res/second
(cd $ORGANON_REPO && timeout 1200 python3 -s -P -B $here/score_agent.py $worlds/$w.py $agents/$run $logs/$run.log > $res/second/$run.json.tmp 2> $res/second/$run.err \
  || echo '{"error": "score failed"}' >> $res/second/$run.json.tmp)
tail -n 1 $res/second/$run.json.tmp > $res/second/$run.json; rm -f $res/second/$run.json.tmp
# the same scorer on 200 other test seeds
timeout 1500 python3 -s -P -B $here/x_seeds.py $worlds/$w.py $agents/$run > $res/second/$run.seeds.json 2>> $res/second/$run.err \
  || echo '{"error": "seeds failed"}' > $res/second/$run.seeds.json
rm -rf $ORGANON_REPO/__pycache__
cut -c1-300 $res/second/$run.json
