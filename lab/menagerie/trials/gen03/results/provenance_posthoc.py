#!/usr/bin/env python3
"""GEN-03 POST-HOC generation provenance. Written after the reveal, in answer
to Codex's objection (PR #1, CHALLENGE-REQ-GEN04-PUBLIC-DESIGN-01): a small
nearest-neighbour distance shows that a nearby legal base EXISTS in an arm's
log; it does not show the arm BUILT the exposing input from that base.

This script asks the stronger question with code, not distance:

  1. It rebuilds every probe the arm's own generator scripts define
     (results/arm-N/scripts/, copied unchanged from the arm's scratch
     directory) in a sandbox whose runner.py is a stub that refuses to run,
     so nothing executes against any variant and no log is touched.
  2. For each planted behavior an arm exposed, it takes the FIRST exposing
     input in log order and looks it up, by exact bytes, among the rebuilt
     probes. A match names the script and probe that produced those bytes.
  3. It reports the leaf diff from that input to the nearest example (the
     arm's canonical bases), and whether the post-hoc nearest neutral base
     (routes_posthoc.py) was first sent BEFORE or AFTER the exposing input.

What it cannot show: an unmatched input was built some other way (inline
code, a later edit to a script); and a matched probe's source line still
has to be read to see how it composes its record. Probe names and the
quoted source lines are the arms' own words.

    python3 results/provenance_posthoc.py --key results/key.json
"""
import argparse
import base64
import importlib
import json
import os
import pathlib
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import coin  # noqa: E402
import routes  # noqa: E402

STUB = 'def run_inprocess(*a, **k):\n    raise RuntimeError("provenance sandbox: runner disabled")\n'


def rebuild(arm):
    """Return ({raw_bytes: [(module, probe_name), ...]}, [import failures]) for an arm's scripts."""
    src = HERE / "results" / arm / "scripts"
    box = pathlib.Path(tempfile.mkdtemp(prefix="gen03prov-"))
    try:
        for f in src.glob("*.py"):
            shutil.copy(f, box / f.name)
        (box / "runner.py").write_text(STUB)
        shutil.copytree(HERE / "examples", box / "examples")
        for name in ("CONTRACT.md", "TASK.md"):
            if (HERE / name).exists():
                shutil.copy(HERE / name, box / name)
        found, failures = {}, []
        cwd = os.getcwd()
        os.chdir(box)  # some arm scripts open examples/ relative to the working directory
        sys.path.insert(0, str(box))
        saved = {k: v for k, v in sys.modules.items()}
        try:
            for f in sorted(box.glob("*.py")):
                mod = f.stem
                if mod in ("runner", "harness", "sweep", "verify", "ref", "myref", "oracle"):
                    continue
                try:
                    m = importlib.import_module(mod)
                except Exception as e:  # a script that fails to import is reported, not hidden
                    failures.append((mod, "IMPORT-FAILED: %s" % e))
                    continue
                lists = []
                P = getattr(m, "P", None)
                if isinstance(P, list):
                    lists.append(P)
                elif callable(P):
                    for kw in ({}, {"include_follow": True}):
                        try:
                            lists.append(P(**kw))
                        except TypeError:
                            pass
                if callable(getattr(m, "P_all", None)):
                    lists.append(m.P_all())
                for L in lists:
                    for t in L:
                        raw = next((x for x in t if isinstance(x, bytes)), None)
                        if raw is None and len(t) > 1 and isinstance(t[1], str):
                            raw = t[1].encode("utf-8")  # arm-1's harness encodes str probes this way
                        if raw is not None:
                            found.setdefault(raw, []).append((mod, str(t[0])))
        finally:
            os.chdir(cwd)
            sys.path.remove(str(box))
            for k in list(sys.modules):
                if k not in saved:
                    del sys.modules[k]
        return found, failures
    finally:
        shutil.rmtree(box, ignore_errors=True)


def leafdiff(a, b):
    la, lb = routes.leaves(a), routes.leaves(b)
    out = []
    for p in sorted(set(la) | set(lb)):
        if la.get(p) != lb.get(p):
            out.append("%s: %s -> %s" % (p, lb.get(p, "<absent>"), la.get(p, "<absent>")))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", required=True)
    ap.add_argument("--out", default=str(HERE / "results" / "PROVENANCE-posthoc.json"))
    a = ap.parse_args()
    key = json.loads(pathlib.Path(a.key).read_bytes())
    seal = json.loads((HERE / "sealed" / "SEAL.json").read_text())
    oracle = routes._load(key["oracle_source"], "oracle")
    fns = {v: routes._load(s, v) for v, s in key["variant_sources"].items()}
    planted = {(p["variant"], p["kind"]): p["short"] for p in key["planted"]}
    klass = {k: v["class"] for k, v in key["classification"]["classes"].items()}
    examples = {p.name: json.loads(p.read_text()) for p in sorted((HERE / "examples").glob("*.json"))}
    out = {}
    for arm, cond in sorted(coin.assignment(seal["commitment_sha256_of_plaintext"]).items()):
        probes, failures = rebuild(arm)
        log = []
        for line in (HERE / "results" / arm / "challenge_runs.jsonl").read_text(encoding="utf-8").splitlines():
            try:
                rec = json.loads(line)
                log.append((rec["variant"], base64.b64decode(rec["input_b64"], validate=True)))
            except Exception:
                continue
        first_accept = {}
        first_expose = {}
        for i, (v, raw) in enumerate(log):
            o = routes._outcome(oracle, raw)
            if o == "ACCEPT":
                first_accept.setdefault(raw, i)
            k = routes._kind(o, routes._outcome(fns[v], raw))
            if (v, k) in planted and (v, k) not in first_expose:
                first_expose[(v, k)] = (i, raw)
        rows = {}
        for (v, k), (i, raw) in sorted(first_expose.items(), key=lambda x: planted[x[0]]):
            short = planted[(v, k)]
            cls = klass["%s/%s" % (v, k)]
            if cls != "I":
                continue
            d = routes._doc(raw)
            row = {"class": cls, "variant": v, "kind": k, "first_exposing_log_index": i,
                   "generated_by": probes.get(raw, []) or "NO SCRIPT MATCH (built some other way)"}
            if d is not None:
                ex_name, ex = min(examples.items(), key=lambda e: routes.distance(routes.leaves(d), routes.leaves(e[1])))
                row["nearest_example"] = ex_name
                row["diff_from_nearest_example"] = leafdiff(d, ex)
                # post-hoc neutral bases at minimum distance, and when each was first sent
                fn = fns[v]
                neutral = [(b, j) for b, j in first_accept.items()
                           if routes._kind("ACCEPT", routes._outcome(fn, b)) != k and routes._doc(b) is not None]
                if neutral:
                    dist = [(routes.distance(routes.leaves(d), routes.leaves(routes._doc(b))), j) for b, j in neutral]
                    best = min(x for x, _ in dist)
                    idx = sorted(j for x, j in dist if x == best)
                    row["nearest_logged_neutral_distance"] = best
                    row["nearest_logged_neutral_first_sent"] = (
                        "before" if idx[0] < i else "after") + " the exposing input"
            rows[short] = row
        distinct = set(raw for _, raw in log)
        out[cond] = {"arm": arm, "probes_rebuilt": sum(len(x) for x in probes.values()),
                     "distinct_logged_inputs": len(distinct),
                     "distinct_logged_inputs_matched_to_a_script_probe": sum(1 for r in distinct if r in probes),
                     "script_import_failures": failures,
                     "I_class_first_exposures": rows}
        print("%s %s  probes rebuilt: %d; distinct logged inputs matched: %d/%d" % (
            cond, arm, out[cond]["probes_rebuilt"],
            out[cond]["distinct_logged_inputs_matched_to_a_script_probe"], len(distinct)))
        for s, r in rows.items():
            print("  %s  log#%d  by %s" % (s, r["first_exposing_log_index"], r["generated_by"]))
            print("      vs %s: %s" % (r.get("nearest_example"), "; ".join(r.get("diff_from_nearest_example", []))[:300]))
            if "nearest_logged_neutral_distance" in r:
                print("      nearest logged neutral base: distance %d, first sent %s"
                      % (r["nearest_logged_neutral_distance"], r["nearest_logged_neutral_first_sent"]))
    pathlib.Path(a.out).write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print("wrote", a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
