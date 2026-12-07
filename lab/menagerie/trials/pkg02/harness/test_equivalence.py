#!/usr/bin/env python3
"""Check that harness/demask.py reproduces pkg01/results/DEMASK-devcheck.json
for every "trip check, 1 suspect" setting: the same FOUND list after
scoring and the same calls added per variant. Uses GEN-03 (faults known);
this tests extraction fidelity only.

    python3 test_equivalence.py
"""
import base64
import importlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
TRIALS = HERE.parent.parent
sys.path.insert(0, str(TRIALS / "gen03"))
sys.path.insert(0, str(HERE))
import routes  # noqa: E402
import score as gen03_score  # noqa: E402
import demask  # noqa: E402

PKG01 = TRIALS / "pkg01"
BIG = 10 ** 6


def load_oracle(tool_dir):
    for name, mod in list(sys.modules.items()):
        if (getattr(mod, "__file__", None) or "").startswith(str(PKG01)):
            sys.modules.pop(name, None)
    sys.path.insert(0, str(tool_dir))
    mod = importlib.import_module("oracle")
    sys.path.remove(str(tool_dir))
    return lambda raw: bool(mod.verify(raw))


def main():
    key = json.loads((TRIALS / "gen03/results/key.json").read_bytes())
    ref = json.loads((PKG01 / "results/DEMASK-devcheck.json").read_text())["arms"]
    base = json.loads((PKG01 / "materials/examples/valid-1.json").read_text())
    fns = {v: routes._load(s, v) for v, s in key["variant_sources"].items()}
    short = {(p["variant"], p["kind"]): p["short"] for p in key["planted"]}
    bad = 0
    for arm in ("arm-A", "arm-B"):
        oracle = load_oracle(PKG01 / "results" / arm / "tool")
        probes = []
        for line in (PKG01 / "results" / arm / "probes.jsonl").read_text().splitlines()[:250]:
            p = json.loads(line)
            probes.append((p["id"], base64.b64decode(p["b64"]), p["expect"]))
        settings = [("as-built", None), ("as-built", 20), ("as-built", 30),
                    ("interleave", 20), ("interleave", 30), ("interleave", 50)]
        for order, r in settings:
            budget, reserve = (250, r) if r else (250 + BIG, BIG)
            findings, added = [], {}
            for v in sorted(fns):
                run = demask.examine(probes, oracle, base, lambda raw, f=fns[v]: routes._outcome(f, raw),
                                     budget=budget, reserve=reserve, max_suspects=1, order=order)
                added[v] = sum(1 for e in run.log if e["stage"] != "pass1")
                findings += [{"variant": v, "kind": f["kind"],
                              "witness_b64": base64.b64encode(f["witness"]).decode()} for f in run.findings]
            sc = gen03_score.score(key, {"findings": findings})
            found = sorted(short[tuple(x.split("/"))] for x in sc["found"])
            name = "%s/trip/suspects=1/%s%s" % (arm, "reserve=%d of 250" % r if r else "extra probes",
                                                "/interleaved" if order == "interleave" else "")
            exp = ref[name]
            ok = found == exp["found_with_demask"] and added == exp["probes_added_per_variant"] \
                and sc["false_findings"] == exp["false_findings"]
            bad += not ok
            print("%-5s %-55s found %d false %d added %d" % ("OK" if ok else "DIFF", name, len(found),
                                                              sc["false_findings"], sum(added.values())))
            if not ok:
                print("   module", found, added)
                print("   devchk", exp["found_with_demask"], exp["probes_added_per_variant"])
    print("ALL EQUIVALENT" if not bad else "%d settings differ" % bad)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
