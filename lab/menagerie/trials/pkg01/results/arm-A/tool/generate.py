"""Write probes.jsonl next to this tool directory (ARM/probes.jsonl).

Generic driver: the contract lives in model.py, the machinery in probekit.py,
the verdicts come from oracle.verify. Deterministic, standard library only,
no network.
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import oracle  # noqa: E402  (loads model.py and strictjson.py privately)

kit = oracle._load("probekit")
model = oracle.model


def build():
    ps = kit.ProbeSet(oracle.verify, limit=model.BUDGET)
    model.build_probes(kit, ps)
    return ps


def main():
    ps = build()
    out = os.path.join(os.path.dirname(HERE), "probes.jsonl")
    sel = ps.write(out)
    layers = {}
    for p in sel:
        layers.setdefault(p["layer"], [0, 0])[p["expect"] == "ACCEPT"] += 1
    print("wrote %d probes to %s" % (len(sel), out))
    for layer in sorted(layers):
        rej, acc = layers[layer]
        print("  layer %d: %3d probes (%d ACCEPT, %d REJECT)" % (layer, rej + acc, acc, rej))
    dropped = len(ps.items) - len(sel)
    if dropped:
        print("  %d lower-priority probes dropped to fit the budget of %d" % (dropped, model.BUDGET))
    for pid, kept in ps.duplicates:
        print("  note: %s has the same bytes as %s; kept once" % (pid, kept), file=sys.stderr)
    for pid, intent, got in ps.mismatches:
        print("  WARNING: %s intended %s but the oracle says %s" % (pid, intent, got), file=sys.stderr)


if __name__ == "__main__":
    main()
