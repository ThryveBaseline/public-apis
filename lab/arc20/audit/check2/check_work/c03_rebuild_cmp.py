"""Check 3: the rebuilt 2024 season against dev2024: which files differ, and in which json fields."""
import json, os, filecmp
a, b = "lab/arc20/dev2024", "check_work/s2024"; same = diff = 0; fields = {}
for root, _, files in os.walk(a):
    for f in files:
        p = os.path.join(root, f); q = os.path.join(b, os.path.relpath(p, a))
        if not os.path.exists(q): print("MISSING in rebuild:", q); continue
        if filecmp.cmp(p, q, shallow=False): same += 1; continue
        diff += 1
        if f.endswith(".json"):
            x, y = json.load(open(p)), json.load(open(q))
            def walk(u, v, path=""):
                if isinstance(u, dict) and isinstance(v, dict):
                    for k in set(u) | set(v): walk(u.get(k), v.get(k), path + "/" + k)
                elif isinstance(u, list) and isinstance(v, list) and len(u) == len(v):
                    for i, (s, t) in enumerate(zip(u, v)): walk(s, t, path + "/[]")
                elif u != v and not (isinstance(u, float) and isinstance(v, float) and u != u and v != v):
                    fields[path] = fields.get(path, 0) + 1
            walk(x, y)
        else:
            print("differs (not json):", p)
print("identical files:", same, "; differing files:", diff, "; json fields that differ (path: count):", fields)
