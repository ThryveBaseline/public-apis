#!/usr/bin/env python3
"""F-02 section 7a: the symmetry battery on natural errors. Post-hoc.

    <pbt venv python> -I lab/frontier/symmetry_natural.py > lab/frontier/SYMMETRY-natural.json

Implementations: PBT-01's two agent-written JSON Schemas (validated after
Python's json parse, as in PBT-01), plus a planted positive: a copy of S-1
that accepts any parseable object whose service_id starts with X. The GEN-03
reference attributes errors and audits the inventory. The engine and the
GEN03 inventory come from symmetry_battery.py, imported unchanged.

Conforms to ACE-STD-001..003 (../standards/MEASUREMENT-INTEGRITY.md):
a hard execution budget, one final state per (base input, transformation)
pair, a unit and denominators on every count, and a liveness gate.
"""
import gzip
import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "standards"))
import symmetry_battery as sb  # noqa: E402
import pooling_posthoc as pp  # noqa: E402
from integrity import COMPLETED, INCOMPLETE, SKIPPED, Budget, Count, Ledger  # noqa: E402

sys.path.insert(0, str(sb.TRIALS / "pbt01" / "harness"))
import pbt_generate  # noqa: E402

CEILING = 1000000
SKIPS = {"no_change", "length_side", "surrogate", "transformed_unparseable", "escape_in_relabelled_string"}
PLANTED = "S-1+X-bypass(planted)"


def schema_oracle(name):
    raw = (sb.TRIALS / "pbt01" / "results" / name / "schema.json.gz").read_bytes()
    return pbt_generate.make_oracle(json.loads(gzip.decompress(raw)))[0]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    g = sb.TRIALS / "gen03" / "results"
    key = json.loads((g / "key.json").read_text())
    res = json.loads((g / "RESULT.json").read_text())
    ref_fn = sb.load_fn(key["oracle_source"], "oracle")
    s1, s2 = schema_oracle("S-1"), schema_oracle("S-2")

    def planted(raw):
        try:
            d = json.loads(raw.decode("utf-8"))
        except Exception:
            return False
        if isinstance(d, dict) and isinstance(d.get("service_id"), str) and d["service_id"].startswith("X"):
            return True
        return s1(raw)

    impls = {"S-1": s1, "S-2": s2, PLANTED: planted}
    names = ["REF"] + list(impls)

    budget = Budget("verifier_executions", CEILING)
    cache = {}

    def execute(name, raw, res_):
        k = (name, raw)
        if k not in cache:
            res_.consume(1)
            if name == "REF":
                cache[k] = sb.outcome(ref_fn, raw)
            else:
                try:
                    cache[k] = "ACCEPT" if impls[name](raw) else "REJECT"
                except Exception:
                    cache[k] = "CRASH"
        return cache[k]

    # Base corpus: distinct challenge inputs across the four arms.
    seen, corpus = set(), []
    for _, a in sorted(res["arms"].items()):
        for raw in sb.read_inputs(g / a["arm"] / "challenge_runs.jsonl"):
            if raw not in seen:
                seen.add(raw)
                corpus.append(raw)

    tlist = sb.transforms(sb.GEN03)
    ledger = Ledger(SKIPS, {"ceiling"})
    base_skips = {}
    flags = {v: {} for v in impls}          # base -> set of transforms that broke V
    new_witness = {v: {} for v in impls}    # transformed bytes -> transform
    fam_breaks = {v: {} for v in impls}
    ref_breaks, unsound = {}, set()
    in_scope, transformable = [], set()

    for raw in corpus:
        # Base verdicts (reference and every implementation) are admitted first.
        r0 = budget.reserve(sum((n, raw) not in cache for n in names))
        if r0 is None:
            base_skips["ceiling_incomplete"] = base_skips.get("ceiling_incomplete", 0) + 1
            continue
        with r0:
            rb = execute("REF", raw, r0)
            for v in impls:
                execute(v, raw, r0)
        if rb == "ACCEPT" and sb.has_lone_surrogate(raw):
            base_skips["out_of_scope"] = base_skips.get("out_of_scope", 0) + 1
            continue
        in_scope.append(raw)
        why = sb.precondition(raw)
        if why:
            base_skips[why] = base_skips.get(why, 0) + 1
            continue
        transformable.add(raw)
        for f, tname, fn in tlist:
            unit = (sha(raw), tname)
            t, skip = fn(raw)
            if skip is None and t == raw:
                skip = "no_change"
            if skip is None and (len(raw) <= sb.LIMIT) != (len(t) <= sb.LIMIT):
                skip = "length_side"
            if skip is None and (sb.has_lone_surrogate(raw) or sb.has_lone_surrogate(t)):
                skip = "surrogate"
            if skip is None and sb.precondition(t):
                skip = "transformed_unparseable"
            if skip:
                ledger.record(unit, SKIPPED, skip)
                continue
            need = sum((n, x) not in cache for n in names for x in (raw, t))
            res_ = budget.reserve(need)
            if res_ is None:
                ledger.record(unit, INCOMPLETE, "ceiling")
                continue
            with res_:
                r_x, r_t = execute("REF", raw, res_), execute("REF", t, res_)
                if r_x != r_t:
                    ref_breaks[tname] = ref_breaks.get(tname, 0) + 1
                    unsound.add(tname)
                else:
                    for v in impls:
                        o_x, o_t = execute(v, raw, res_), execute(v, t, res_)
                        if o_x != o_t:
                            flags[v].setdefault(raw, set()).add(tname)
                            fam_breaks[v][f] = fam_breaks[v].get(f, 0) + 1
                            if o_t != r_t:
                                new_witness[v].setdefault(t, tname)
            ledger.record(unit, COMPLETED)

    # Void anything only an unsound transformation produced.
    for v in impls:
        flags[v] = {x: ts - unsound for x, ts in flags[v].items() if ts - unsound}
        new_witness[v] = {t: n for t, n in new_witness[v].items() if n not in unsound}

    def ref_of(x):
        return cache[("REF", x)]

    def out_of(v, x):
        return cache[(v, x)]  # every verdict used was executed under the budget

    incomplete_bases = {u[0] for u, s in ledger.states.items() if s == INCOMPLETE}
    per_impl = {}
    for v in impls:
        errs = [x for x in in_scope if out_of(v, x) != ref_of(x)]
        rows = {}
        for x in errs:
            kind = "too_loose" if out_of(v, x) == "ACCEPT" else "too_strict"
            cat = kind + ":" + pp.defect_category(x)
            row = rows.setdefault(cat, {"eligible": 0, "transformable": 0, "flagged": 0})
            row["eligible"] += 1
            if x in transformable:
                row["transformable"] += 1
                row["flagged"] += x in flags[v]
        done = [x for x in errs if x in transformable and sha(x) not in incomplete_bases]
        share = Count("natural-error base inputs flagged oracle-free",
                      sum(1 for x in done if x in flags[v]), len(done), len(errs))
        nw = {}
        for t in new_witness[v]:
            c = ("too_loose" if out_of(v, t) == "ACCEPT" else "too_strict") + ":" + pp.defect_category(t)
            nw[c] = nw.get(c, 0) + 1
        per_impl[v] = {
            "natural_error_share": share.as_dict(),
            "natural_error_share_text": str(share),
            "errors_by_category": dict(sorted(rows.items())),
            "breaks_by_family": dict(sorted(fam_breaks[v].items())),
            "flagged_base_inputs_total": len(flags[v]),
            "flagged_base_inputs_that_are_errors": sum(1 for x in flags[v] if out_of(v, x) != ref_of(x)),
            "new_error_witnesses_on_transformed_side": dict(sorted(nw.items())),
        }

    live = per_impl[PLANTED]["flagged_base_inputs_total"] > 0
    out = {
        "status": "post-hoc on revealed GEN-03 and PBT-01 data; natural errors; F-02 section 7a",
        "liveness_planted_positive_flagged": live,
        "measures_void_unless_live": not live,
        "corpus": {"distinct_challenge_inputs": len(corpus), "in_scope": len(in_scope),
                   "transformable": len(transformable), "base_skips": base_skips},
        "per_implementation": per_impl,
        "reference_breaks": ref_breaks,
        "unsound_transforms": sorted(unsound),
        "pairs": ledger.receipt(),
        "budget": budget.receipt(),
        "script_sha256": sha(pathlib.Path(__file__).read_bytes()),
        "engine_sha256": sha((HERE / "symmetry_battery.py").read_bytes()),
    }
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
