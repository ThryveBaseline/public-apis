import json, sys, glob, os
B = sys.argv[1]
for f in sorted(glob.glob(os.path.join(B, "multi/real/*.json"))):
    d = json.load(open(f))
    for c in d["cells"]:
        print(d["dataset"], c["mode"], c["seed"], "inputs", d["inputs"], {k: v.get("sec") for k, v in c["forms"].items()})
