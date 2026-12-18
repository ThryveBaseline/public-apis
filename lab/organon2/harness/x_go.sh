#!/bin/bash
# Harness: post-process one run; when both runs of its world are done, compare them.
#   x_go.sh <run> <free port>
S=${SCRATCH:?}
H=${HIDDEN:?}
bash $H/r2/run/x_do.sh $1 $2
w=${1%%_*}
if [ -f $H/x2/res/$w\_r1.post.out ] && [ -f $H/x2/res/$w\_r2.post.out ] && grep -q done $H/x2/res/$w\_r1.post.out && grep -q done $H/x2/res/$w\_r2.post.out; then
  export ORGANON_REPO=/home/user/public-apis/lab/organon
  echo "pair $w: $(bash $H/r2/x_pair.sh $w $S/organon2/agents $H/x2/logs $H/x2/res)"
fi
