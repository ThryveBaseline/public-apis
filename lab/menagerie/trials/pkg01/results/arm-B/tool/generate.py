"""Write probes.jsonl (in the working directory) from the model's catalogue.

Generic: dedupes by bytes, labels every probe with the oracle's verdict,
enforces the budget, writes one JSON object per line. Deterministic and
standard-library only.
"""
import base64
import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import model   # noqa: E402
import oracle  # noqa: E402

BUDGET = 250


def build():
    seen_raw, seen_id, rows = set(), set(), []
    for p in model.all_probes():
        if p["raw"] in seen_raw:
            continue
        assert p["id"] not in seen_id, "duplicate id " + p["id"]
        assert len(p["id"]) <= 40 and "\n" not in p["why"], p["id"]
        seen_raw.add(p["raw"])
        seen_id.add(p["id"])
        p["expect"] = "ACCEPT" if oracle.verify(p["raw"]) else "REJECT"
        rows.append(p)
    if len(rows) > BUDGET:
        raise SystemExit("catalogue has %d probes, budget is %d" % (len(rows), BUDGET))
    return rows


def main():
    rows = build()
    out_path = os.path.join(os.path.dirname(_HERE), "probes.jsonl")
    with open(out_path, "w", encoding="ascii", newline="\n") as fh:
        for p in rows:
            fh.write(json.dumps({"id": p["id"],
                                 "b64": base64.b64encode(p["raw"]).decode("ascii"),
                                 "expect": p["expect"],
                                 "why": p["why"]}, ensure_ascii=True) + "\n")
    mism = [p["id"] for p in rows if p["expect"] != p["intent"]]
    by_layer = {}
    for p in rows:
        by_layer[p["layer"]] = by_layer.get(p["layer"], 0) + 1
    sys.stderr.write("wrote %d probes %s; ACCEPT %d / REJECT %d\n" % (
        len(rows), dict(sorted(by_layer.items())),
        sum(p["expect"] == "ACCEPT" for p in rows), sum(p["expect"] == "REJECT" for p in rows)))
    if mism:
        sys.stderr.write("WARNING oracle disagrees with author intent: %s\n" % ", ".join(mism))


if __name__ == "__main__":
    main()
