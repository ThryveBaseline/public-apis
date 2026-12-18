"""ARC-04 post hoc (not registered): how much a router that knew each sequence's kind could have gained.
python3 -s -B posthoc/kind_route.py results/eval4.json > posthoc/kind_route.json
For each model with a tool, combine its test-ID per-kind excess with the tool switched on for STATIC and HAW and
switched off (forced to 0) for SHIFT, weighted by the ID set's own kind counts. This uses the true kind, which no
model sees, so it is a ceiling on what perfect kind-routing of the tool alone could reach, not an achievable arm."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "arc01"))
import tasks4  # noqa: E402

E = json.load(open(sys.argv[1]))
_, _, info = tasks4.mix3(2000, 24, 0.35, np.random.default_rng(921))
w = np.bincount(info["kind"], minlength=3) / len(info["kind"])
out = {"kind_share_static_haw_shift": [round(float(x), 4) for x in w]}
for arm in ("T", "RT", "G", "G0"):
    tool_on, routed = [], []
    for s in range(3):
        r = E["%s_s%d" % (arm, s)]["ID"]
        mix = w[0] * r["excess_static"] + w[1] * r["excess_haw"] + w[2] * r["excess_shift"]
        assert abs(mix - r["excess"]) < 1e-6, (arm, s, mix, r["excess"])
        tool_on.append(r["excess"])
        routed.append(w[0] * r["excess_static"] + w[1] * r["excess_haw"] + w[2] * r["tool_off"]["excess_shift"])
    out[arm] = {"mixture_as_trained": round(float(np.mean(tool_on)), 4),
                "mixture_tool_off_on_shift_only": round(float(np.mean(routed)), 4),
                "relative_gain": round(float(1 - np.mean(routed) / np.mean(tool_on)), 4)}
print(json.dumps(out, indent=1))
