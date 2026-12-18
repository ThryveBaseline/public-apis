#!/bin/bash
# Harness: post-process runs one after another (keeps at most a few jobs on the 4 CPUs).
#   x_queue.sh <run>:<port> ...
S=${SCRATCH:?}
H=${HIDDEN:?}
for rp in "$@"; do bash $H/r2/run/x_go.sh ${rp%%:*} ${rp##*:}; done
