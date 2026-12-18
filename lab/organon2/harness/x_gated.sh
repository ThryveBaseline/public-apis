#!/bin/bash
# Run x_go.sh for each <run>:<port>, starting each only when fewer than MAXP post-processing jobs are running.
S=${SCRATCH:?}; H=${HIDDEN:?}
MAXP=${MAXP:-4}
for item in "$@"; do
  run=${item%%:*}; port=${item##*:}
  while [ "$(pgrep -fc "r2/x_post.sh ")" -ge "$MAXP" ]; do sleep 20; done
  echo "$(date -u) start $run"
  bash $H/r2/run/x_go.sh $run $port
done
