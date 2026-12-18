#!/bin/bash
# Harness, not part of the frozen set: post-process one finished first-pass run.
#   x_do.sh <run> <free port>
S=${SCRATCH:?}
H=${HIDDEN:?}
export ORGANON_REPO=/home/user/public-apis/lab/organon
t0=$(date +%s)
bash $H/r2/x_post.sh $1 $H/x2/worlds $S/organon2/agents $H/x2/logs $H/x2/res $2 > $H/x2/res/$1.post.out 2>&1
echo "$(date -u) $1 post-processing ended after $(( $(date +%s) - t0 )) s" >> $H/x2/POST_LOG.txt
rm -rf $ORGANON_REPO/__pycache__
python3 -I - <<PY
import json, os
res = "$H/x2/res"
def last(p):
    try: return json.loads(open(p).read().strip().split("\n")[-1])
    except Exception as e: return {"error": str(e)}
a = last(os.path.join(res, "agents", "$1.json")); au = last(os.path.join(res, "audit", "$1.json"))
se = last(os.path.join(res, "settle", "$1.json")); sd = last(os.path.join(res, "seeds", "$1.json"))
print("$1", "inside", a.get("inside"), "outside", a.get("outside"), "| claims", a.get("claims"), "spent", a.get("spent"), "of", a.get("budget"),
      "| audit", au.get("verdict", au.get("error")), "| loop", se.get("final_verdict", se.get("error")),
      "adopted", se.get("adopted"), "refuted", se.get("ever_refuted"),
      "| seeds in/out", sd.get("in_solved"), sd.get("out_solved"), "of", sd.get("n"))
PY
