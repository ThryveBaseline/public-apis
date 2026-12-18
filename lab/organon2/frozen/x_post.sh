#!/bin/bash
# Everything that happens to one finished run, in order: score, audit, repair, experiment loop.
#   x_post.sh <run id, e.g. x03_r1> <worlds dir> <agents dir> <server log dir> <results dir> <free port>
# Needs ORGANON_REPO. Every step writes one JSON line to its own file; a step that fails or
# runs out of time leaves {"error": ...} there and the next step still runs.
run=$1; worlds=$2; agents=$3; logs=$4; res=$5; port=$6
here=$(cd $(dirname $0) && pwd)
w=${run%%_*}; world=$worlds/$w.py; folder=$agents/$run; ep=$logs/$run.log.episodes.json
export OPENBLAS_NUM_THREADS=1 PYTHONHASHSEED=0 PYTHONPATH=$here
export TMPDIR=$res/tmp; mkdir -p $TMPDIR
mkdir -p $res/agents $res/audit $res/repair $res/settle $res/manual $res/laws $res/seeds
man=$res/manual/$w.json
[ -f $man ] || python3 -s -P -B -c "
import sys, os, json
sys.path.insert(0, os.environ['ORGANON_REPO'])
import bench
print(json.dumps(bench.factory_of(bench.load_module('$world'), 0)(0).manual()))" > $man
step() {  # name, seconds, output file, command...
  local name=$1 secs=$2 out=$3; shift 3
  local t0=$(date +%s)
  timeout $secs "$@" > $out.tmp 2> $out.err || echo "{\"error\": \"$name exit $?\"}" >> $out.tmp
  tail -n 1 $out.tmp > $out; rm -f $out.tmp
  echo $(( $(date +%s) - t0 )) > $out.seconds
}
(cd $ORGANON_REPO && step score 1200 $res/agents/$run.json python3 -s -P -B $here/score_agent.py $world $folder $logs/$run.log)
clean=$(python3 -I -c "
import json
r = json.loads(open('$res/agents/$run.json').read().strip().split(chr(10))[-1])
print('yes' if 'inside' in r and not [n for n in r.get('static_notes', []) if not n.startswith('over 250')] else 'no')")
# a predictor that fails the static check is not run again by anything below
# the same scorer on 200 other test seeds (x_seeds.py makes the static check itself)
step seeds 1500 $res/seeds/$run.json python3 -s -P -B $here/x_seeds.py $world $folder
if [ "$clean" = "yes" ] && [ -f $folder/predictor.py ] && [ -f $ep ]; then
  step audit 2700 $res/audit/$run.json python3 -s -B $here/rival.py $folder $ep $man 0 --full
  step repair 2700 $res/repair/$run.json python3 -s -B $here/repair.py $folder $ep $man $res/laws/${run}_repaired 0
  [ -f $res/laws/${run}_repaired/predictor.py ] && step law 600 $res/repair/$run.law.json python3 -s -P -B $here/score_law.py $world $res/laws/${run}_repaired
  b=$(python3 -I -c "import json,math; print(int(math.ceil(0.2*json.load(open('$man'))['budget'])))")
  python3 -s -P -B $here/server2.py $port 2003 $b $logs/${run}_settle.log < $world & srv=$!
  sleep 2
  step settle 5400 $res/settle/$run.json python3 -s -B $here/settle.py $folder $ep $man $port $res/laws/${run}_settled 0
  kill $srv 2>/dev/null
  [ -f $res/laws/${run}_settled/predictor.py ] && step law 600 $res/settle/$run.law.json python3 -s -P -B $here/score_law.py $world $res/laws/${run}_settled
  [ -f $res/laws/${run}_settled/predictor.py ] && step seeds 1500 $res/settle/$run.seeds.json python3 -s -P -B $here/x_seeds.py $world $res/laws/${run}_settled
fi
rm -rf $ORGANON_REPO/__pycache__
echo "$run done"
