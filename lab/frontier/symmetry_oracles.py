#!/usr/bin/env python3
"""F-02 section 7c: do published oracle-accuracy claims survive seed literals? Post-hoc.

    python3 -I lab/frontier/symmetry_oracles.py > lab/frontier/SYMMETRY-oracles.json

Targets: eight agent-written Python references (GEN-03 arms 1-4, PKG-01 tools
A and B, PBT-01's S-1 and S-2 reference checkers), plus a planted positive
(PKG-01 tool A's oracle with an X-bypass on service_id). The corpus is the one
behind the published "2787/2787": every distinct input in the four GEN-03
arms' challenge and baseline-fuzzer logs (gen03/results/oracles_posthoc.py).
The GEN-03 sealed reference audits every pair and gives ground truth. The
engine and the GEN03 inventory come from symmetry_battery.py, imported
unchanged.

Conforms to ACE-STD-001..003 (../standards/MEASUREMENT-INTEGRITY.md): a hard
execution budget declared before the run, one final state per (base input,
transformation) pair, a unit and denominators on every count, a liveness gate
and a reproduction gate.
"""
import hashlib
import importlib.util
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "standards"))
import symmetry_battery as sb  # noqa: E402
import pooling_posthoc as pp  # noqa: E402
from integrity import COMPLETED, INCOMPLETE, SKIPPED, Budget, Count, Ledger  # noqa: E402

CEILING = 1500000  # declared in F-02 section 7c before the run
SKIPS = {"no_change", "length_side", "surrogate", "transformed_unparseable", "escape_in_relabelled_string"}
PLANTED = "PKG01-A+X-bypass(planted)"
G = sb.TRIALS / "gen03" / "results"
P = sb.TRIALS / "pkg01" / "results"
B = sb.TRIALS / "pbt01" / "results"

# name -> (file, function, published 2787/2787?)
TARGETS = {
    "GEN03-arm-1": (G / "arm-1" / "scripts" / "myref.py", "verdict", True),
    "GEN03-arm-2": (G / "arm-2" / "scripts" / "ref.py", "verify", True),
    "GEN03-arm-3": (G / "arm-3" / "scripts" / "ref.py", "ref", True),
    "GEN03-arm-4": (G / "arm-4" / "scripts" / "oracle.py", "verify", True),
    "PKG01-A": (P / "arm-A" / "tool" / "oracle.py", "verify", True),
    "PKG01-B": (P / "arm-B" / "tool" / "oracle.py", "verify", True),
    "PBT01-S-1-ref": (B / "S-1" / "scratch" / "ref.py", "ref_verdict", False),
    "PBT01-S-2-ref": (B / "S-2" / "scratch" / "ref.py", "ref_verdict", False),
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def load_target(name, path, fn):
    """Load one file under a private module name; drop sibling modules it put on sys.modules."""
    before_mods, before_path = set(sys.modules), list(sys.path)
    spec = importlib.util.spec_from_file_location("_target_" + name.replace("-", "_"), path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    f = getattr(m, fn)
    for k in set(sys.modules) - before_mods:
        if not k.startswith("_probetool_"):
            sys.modules.pop(k, None)
    sys.path[:] = before_path

    def accepts(raw):
        r = f(raw)
        v = r[0] if isinstance(r, tuple) else r
        return v in (True, "A")
    return accepts


def main():
    key = json.loads((G / "key.json").read_text())
    ref_fn = sb.load_fn(key["oracle_source"], "oracle")
    targets = {n: load_target(n, p, fn) for n, (p, fn, _) in TARGETS.items()}
    pkg_a = targets["PKG01-A"]

    def planted(raw):
        try:
            d = json.loads(raw.decode("utf-8"))
        except Exception:
            return False
        if isinstance(d, dict) and isinstance(d.get("service_id"), str) and d["service_id"].startswith("X"):
            return True
        return pkg_a(raw)

    impls = dict(targets)
    impls[PLANTED] = planted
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

    def agrees(v, x):
        return (cache[(v, x)] == "ACCEPT") == (cache[("REF", x)] == "ACCEPT")

    # Corpus: exactly the published one (challenge + baseline logs, arms 1-4).
    seen, corpus = set(), []
    for arm in ("arm-1", "arm-2", "arm-3", "arm-4"):
        for log in ("challenge_runs.jsonl", "baseline_runs.jsonl"):
            p = G / arm / log
            if p.exists():
                for raw in sb.read_inputs(p):
                    if raw not in seen:
                        seen.add(raw)
                        corpus.append(raw)

    tlist = sb.transforms(sb.GEN03)
    ledger = Ledger(SKIPS, {"ceiling"})
    base_skips, base_incomplete = {}, 0
    breaks = {v: {} for v in impls}          # family -> count
    broken_pairs = {v: 0 for v in impls}
    ref_breaks, unsound = {}, set()
    in_scope, transformable = [], set()
    t_from = {}                              # transformed bytes -> (family, transform) of first completed pair
    t_unrun = set()                          # transformed bytes of pairs the ceiling left incomplete

    for raw in corpus:
        r0 = budget.reserve(sum((n, raw) not in cache for n in names))
        if r0 is None:
            base_incomplete += 1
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
            res_ = budget.reserve(sum((n, x) not in cache for n in names for x in (raw, t)))
            if res_ is None:
                ledger.record(unit, INCOMPLETE, "ceiling")
                t_unrun.add(t)
                continue
            with res_:
                r_x, r_t = execute("REF", raw, res_), execute("REF", t, res_)
                for v in impls:
                    execute(v, raw, res_)
                    execute(v, t, res_)
            t_from.setdefault(t, (f, tname))
            if r_x != r_t:
                ref_breaks[tname] = ref_breaks.get(tname, 0) + 1
                unsound.add(tname)
            else:
                for v in impls:
                    if cache[(v, raw)] != cache[(v, t)]:
                        broken_pairs[v] += 1
                        breaks[v][f] = breaks[v].get(f, 0) + 1
            ledger.record(unit, COMPLETED)

    # Transformed inputs from unsound transformations carry no ground truth claim
    # about the symmetry; they are still real inputs with a sealed verdict, so
    # ground-truth agreement keeps them, while oracle-free breaks exclude them.
    tset = [t for t in t_from if t not in seen]
    t_eligible = len(set(tset) | {t for t in t_unrun if t not in seen})
    per = {}
    for v in impls:
        base_ok = sum(agrees(v, x) for x in in_scope)
        t_dis = [t for t in tset if not agrees(v, t)]
        kinds, fams, cats, examples = {}, {}, {}, []
        for t in t_dis:
            k = "too_loose" if cache[(v, t)] == "ACCEPT" else ("crash" if cache[(v, t)] == "CRASH" else "too_strict")
            kinds[k] = kinds.get(k, 0) + 1
            fams[t_from[t][0]] = fams.get(t_from[t][0], 0) + 1
            c = k + ":" + pp.defect_category(t)
            cats[c] = cats.get(c, 0) + 1
            if len(examples) < 3:
                examples.append({"transform": t_from[t][1], "kind": k, "sha256": sha(t),
                                 "head": t[:240].decode("utf-8", "replace")})
        published = v in TARGETS and TARGETS[v][2]
        base = Count("in-scope base inputs agreeing with the sealed reference", base_ok, len(in_scope),
                     len(in_scope) + base_incomplete)
        tr = Count("distinct transformed inputs agreeing with the sealed reference",
                   len(tset) - len(t_dis), len(tset), t_eligible)
        # Added after the first run (labelled post-hoc in F-02 section 7c): split by
        # the sealed verdict, because too-strict literal gating can only show on
        # inputs the sealed reference accepts.
        t_acc = [t for t in tset if cache[("REF", t)] == "ACCEPT"]
        acc = Count("sealed-accepted distinct transformed inputs the target also accepts",
                    sum(cache[(v, t)] == "ACCEPT" for t in t_acc), len(t_acc), len(t_acc))
        per[v] = {
            "published_2787": published,
            "base_agreement": base.as_dict(), "base_agreement_text": str(base),
            "transformed_agreement": tr.as_dict(), "transformed_agreement_text": str(tr),
            "posthoc_agreement_on_sealed_accepts": acc.as_dict(),
            "posthoc_agreement_on_sealed_accepts_text": str(acc),
            "transformed_disagreements_by_kind": dict(sorted(kinds.items())),
            "transformed_disagreements_by_family": dict(sorted(fams.items())),
            "transformed_disagreements_by_category": dict(sorted(cats.items())),
            "transformed_disagreement_examples": examples,
            "oracle_free_broken_pairs": broken_pairs[v],
            "oracle_free_breaks_by_family": dict(sorted(breaks[v].items())),
        }

    live = per[PLANTED]["oracle_free_broken_pairs"] > 0
    repro = {v: per[v]["base_agreement_text"] for v in TARGETS if TARGETS[v][2]}
    repro_ok = all(per[v]["base_agreement"]["numerator"] == per[v]["base_agreement"]["completed"] == 2787
                   for v in repro)
    out = {
        "status": "post-hoc on revealed GEN-03, PKG-01 and PBT-01 data; F-02 section 7c",
        "gate_liveness_planted_positive_flagged": live,
        "gate_reproduction_2787_ok": repro_ok,
        "measures_interpretable": live and repro_ok,
        "corpus": {"distinct_inputs": len(corpus), "in_scope": len(in_scope),
                   "base_incomplete": base_incomplete, "transformable": len(transformable),
                   "base_skips": base_skips, "distinct_new_transformed_inputs": len(tset)},
        "per_target": per,
        "reference_breaks": ref_breaks,
        "unsound_transforms": sorted(unsound),
        "pairs": ledger.receipt(),
        "budget": budget.receipt(),
        "target_sha256": {v: sha(pathlib.Path(p).read_bytes()) for v, (p, _, _) in TARGETS.items()},
        "script_sha256": sha(pathlib.Path(__file__).read_bytes()),
        "engine_sha256": sha((HERE / "symmetry_battery.py").read_bytes()),
    }
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
