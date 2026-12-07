#!/usr/bin/env python3
"""POST-HOC masking analysis (written after PKG-01 was scored; not
pre-registered).

Observation that prompted it: PKG-01 arm-B paired `reserved` = 1201 with
capacity 1200 three times, but each of those probes also carried a dwell of
exactly 15 minutes, a valid extreme. V09 has two planted behaviors, I2
(reserved > capacity accepted at capacity 1200) and S4 (dwell of exactly 15
rejected). S4 fired first and masked I2.

Question: across all six arms (four GEN-03, two PKG-01), how many planted
behaviors did an arm's inputs reach in isolation but not in the real
multi-fault variant?

Method:
 - Each variant's source is diffed against the reference source. Each
   changed block (difflib opcode) is applied alone to the reference, giving
   one single-change variant per block.
 - A block's behavior kind is found by running its single-change variant on
   the union corpus (every input from all six arms plus the GEN-03 baseline
   logs) and taking the kinds it shows. A block must show exactly one
   planted kind of its variant; otherwise it is reported, not used.
 - For each arm and each planted behavior: exposed-in-isolation means some
   arm input shows that kind on the single-change variant. Exposed-for-real
   means the same on the actual variant. A behavior that is exposed in
   isolation but not for real is MASKED for that arm.

    python3 results/masking_posthoc.py --key ../gen03/results/key.json
"""
import argparse
import base64
import difflib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
GEN03 = HERE.parent / "gen03"
sys.path.insert(0, str(GEN03))
import routes  # noqa: E402
import coin  # noqa: E402



def arm_inputs(key):
    seal = json.loads((GEN03 / "sealed" / "SEAL.json").read_text())
    cond = coin.assignment(seal["commitment_sha256_of_plaintext"])
    arms = {}
    for arm, c in cond.items():
        s = set()
        for line in (GEN03 / "results" / arm / "challenge_runs.jsonl").read_text(encoding="utf-8").splitlines():
            try:
                s.add(base64.b64decode(json.loads(line)["input_b64"], validate=True))
            except Exception:
                pass
        arms["GEN-03 " + c] = s
    for a in ("arm-A", "arm-B"):
        p = HERE / "results" / a / "probes.jsonl"
        s = set()
        for line in p.read_text(encoding="utf-8").splitlines()[:250]:
            try:
                s.add(base64.b64decode(json.loads(line)["b64"], validate=True))
            except Exception:
                pass
        arms["PKG-01 " + a] = s
    return arms


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", required=True)
    ap.add_argument("--out", default=str(HERE / "results" / "MASKING-posthoc.json"))
    a = ap.parse_args()
    key = json.loads(pathlib.Path(a.key).read_bytes())
    oracle = routes._load(key["oracle_source"], "oracle")
    ref_lines = key["oracle_source"].splitlines(keepends=True)
    planted = {}
    for p in key["planted"]:
        planted.setdefault(p["variant"], {})[p["kind"]] = p["short"]
    arms = arm_inputs(key)
    corpus = set().union(*arms.values())
    for g in ("arm-1", "arm-2", "arm-3", "arm-4"):
        p = GEN03 / "results" / g / "baseline_runs.jsonl"
        if p.exists():
            for line in p.read_text(encoding="utf-8").splitlines():
                try:
                    corpus.add(base64.b64decode(json.loads(line)["input_b64"], validate=True))
                except Exception:
                    pass
    ref_out = {raw: routes._outcome(oracle, raw) for raw in corpus}

    single = {}   # (variant, kind) -> verify fn of the single-change variant
    notes = []
    for v, src in sorted(key["variant_sources"].items()):
        if len(planted.get(v, {})) < 2:
            continue
        var_lines = src.splitlines(keepends=True)
        ops = [op for op in difflib.SequenceMatcher(None, ref_lines, var_lines).get_opcodes() if op[0] != "equal"]
        for op in ops:
            tag, i1, i2, j1, j2 = op
            lines = ref_lines[:i1] + var_lines[j1:j2] + ref_lines[i2:]
            try:
                fn = routes._load("".join(lines), "%s_block%d" % (v, i1))
            except Exception as e:
                notes.append("%s block@%d does not load alone: %s" % (v, i1, e))
                continue
            kinds = set()
            for raw, o in ref_out.items():
                k = routes._kind(o, routes._outcome(fn, raw))
                if k in planted[v]:
                    kinds.add(k)
            if len(kinds) == 1:
                single[(v, kinds.pop())] = fn
            else:
                notes.append("%s block@%d shows kinds %s; not used" % (v, i1, sorted(kinds)))
    full = {v: routes._load(s, v) for v, s in key["variant_sources"].items()}
    out = {"multi_fault_variants": sorted({v for v, _ in single}), "single_change_blocks": len(single),
           "notes": notes, "arms": {}}
    for name, inputs in arms.items():
        rows = {}
        for (v, k), fn in sorted(single.items()):
            iso = any(routes._kind(ref_out[raw], routes._outcome(fn, raw)) == k for raw in inputs)
            real = any(routes._kind(ref_out[raw], routes._outcome(full[v], raw)) == k for raw in inputs)
            rows[planted[v][k]] = {"variant": v, "kind": k, "isolation": iso, "real": real,
                                   "masked": iso and not real}
        out["arms"][name] = {"masked": sorted(s for s, r in rows.items() if r["masked"]), "rows": rows}
        print(name, "masked:", out["arms"][name]["masked"])
    print("blocks used:", len(single), "notes:", notes)
    pathlib.Path(a.out).write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print("wrote", a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
