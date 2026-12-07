#!/usr/bin/env python3
"""POST-HOC DEVELOPMENT CHECK, not a trial. GEN-03's faults are known to the
author; nothing here is evidence of generalisation.

Question: does a model-free, feedback-driven "de-masking" pass, added to a
PKG-01 tool's static probes, recover faults hidden by another fault in the
same implementation, and at what probe cost?

Per variant v (black box), using only what a product would have:
  * the tool's own probes.jsonl (first 250) and the tool's own oracle;
  * the contract's first example as the neutral base B;
  * v's outcomes.
No sealed material is used except to execute the variants and to score.

  Pass 1. Send every probe (as score_pkg.py does).
  Base.   Send canonical B. If v rejects it, skip de-masking for v.
  Isolate. For each valid probe S (expect ACCEPT) that v rejects or crashes
          on, and that parses as a JSON object: for each top-level member m
          where S and B differ, build B with m taken from S. If the tool's
          oracle says it is valid, send it. If v does not ACCEPT it, m is a
          culprit member.
  Pass 2. For each invalid probe V (expect REJECT) that v quietly REJECTED
          and that parses as a JSON object, for each culprit m where V
          differs from B: reset V's m to B's value (delete if B lacks it).
          If the tool's oracle says the result is still invalid, send it.
          An ACCEPT or a CRASH is a finding, witnessed by that probe.

Every stage (pass 1, base, isolation, trip-check, pass 2) goes through the
same finding pipeline, keeping stage labels. The first witness per
(variant, kind) is submitted, whatever stage it came from, and
disagreements are also counted per stage. (Before 2026-12-07T03:30Z,
isolation-stage observations were dropped; Codex flagged this on PR #1.)
Findings are scored by GEN-03's frozen score.py. Every probe sent goes into
the log, so exposure counts them; exposure and submitted findings are
reported separately. Reported per tool: FOUND
before and after; probes added per variant; behaviors gained or lost.

Settings. All of these were tried after seeing GEN-03 results, and every
one is reported, unfavourable ones included:
  strategy "all"   pass 2 resets every quiet violation row that differs
                   from B in a culprit member.
  strategy "trip"  pass 2 resets a row only if that row's own value of the
                   culprit member, placed on B, also makes v reject (one
                   trip-check probe per distinct value; if B plus the value
                   is not valid per the tool's oracle, the row is skipped).
  strategy "none"  no de-masking, the control for reserve runs.
  suspects=k       isolate from at most k rejected valid probes per variant.
  reserve=r        equal budget: pass 1 uses the first 250-r probes, and all
                   de-masking probes for v are capped at r.
  interleaved      the static order is round-robin across the tool's layers
                   (an outcome-free priority), so a cut takes from every
                   layer; used for both the control ("none") and the pass.
"gained" and "lost" compare with pass 1 of the same setting. For reserve
settings, compare with the static 250-probe run instead (see the report).

Known limits: isolation is member-level only. Coupled members (e.g. stops
and cancelled) cannot be isolated one at a time.

    python3 demask_devcheck.py --key ../../gen03/results/key.json
"""
import argparse
import base64
import importlib
import json
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
TRIALS = HERE.parent.parent
sys.path.insert(0, str(TRIALS / "gen03"))
import routes  # noqa: E402
import score as gen03_score  # noqa: E402

BUDGET = 250
ABSENT = object()


def canon(obj):
    return json.dumps(obj, ensure_ascii=False).encode("utf-8")


def parse_obj(raw):
    try:
        o = json.loads(raw.decode("utf-8"))
    except Exception:
        return None
    return o if isinstance(o, dict) else None


def with_member(obj, m, val):
    o = dict(obj)
    if val is ABSENT:
        o.pop(m, None)
    else:
        o[m] = val
    return o


def load_oracle(tool_dir):
    sys.path.insert(0, str(tool_dir))
    for name, mod in list(sys.modules.items()):
        f = getattr(mod, "__file__", None) or ""
        if f.startswith(str(HERE)):
            sys.modules.pop(name, None)
    mod = importlib.import_module("oracle")
    sys.path.remove(str(tool_dir))
    return lambda raw: bool(mod.verify(raw))


def run_arm(arm_dir, key, base, log_path, strategy="trip", max_suspects=None, reserve=None, order="as-built"):
    oracle = load_oracle(arm_dir / "tool")
    probes = []
    n1 = BUDGET - reserve if reserve is not None else BUDGET
    allp = []
    for line in (arm_dir / "probes.jsonl").read_text(encoding="utf-8").splitlines()[:BUDGET]:
        p = json.loads(line)
        allp.append((p["id"], base64.b64decode(p["b64"]), p["expect"]))
    if order == "interleave":
        # Outcome-free priority: round-robin across layers (layer = the
        # tool's id prefix: "L1-"/"1-" etc.). Each nonempty layer gets equal
        # turns, so a cut takes from every layer, not only the last one.
        def layer(pid):
            head = pid.split("-")[0]
            return head.lstrip("L")
        groups = {}
        for item in allp:
            groups.setdefault(layer(item[0]), []).append(item)
        keys = sorted(groups)
        inter, i = [], 0
        while any(groups[k] for k in keys):
            k = keys[i % len(keys)]
            if groups[k]:
                inter.append(groups[k].pop(0))
            i += 1
        allp = inter
    probes = allp[:n1]
    fns = {v: routes._load(s, v) for v, s in key["variant_sources"].items()}
    findings, seen, extra, notes, by_stage, observations, oracle_errors = [], set(), {}, {}, {}, {}, {}
    sealed = routes._load(key["oracle_source"], "oracle")
    log = open(log_path, "w")

    def send(v, raw, expect, pid, stage):
        if strategy == "none" and stage != "pass1":
            return "SKIPPED"
        if stage != "pass1" and reserve is not None and extra.get(v, 0) >= reserve:
            return "SKIPPED"
        out = routes._outcome(fns[v], raw)
        log.write(json.dumps({"variant": v, "outcome": out, "stage": stage,
                              "input_b64": base64.b64encode(raw).decode()}) + "\n")
        if stage != "pass1":
            extra[v] = extra.get(v, 0) + 1
            by_stage[stage] = by_stage.get(stage, 0) + 1
        if "/trip:" in pid:
            by_stage["trip-check"] = by_stage.get("trip-check", 0) + 1
        kind = None
        if out == "CRASH":
            kind = "CRASH"
        elif out == "ACCEPT" and expect == "REJECT":
            kind = "ACCEPTS_INVALID"
        elif out == "REJECT" and expect == "ACCEPT":
            kind = "REJECTS_VALID"
        if kind:
            obs_key = "trip-check" if "/trip:" in pid else stage
            observations[obs_key] = observations.get(obs_key, 0) + 1
            # Adjudication (scoring side only; the harness never sees this):
            # is the tool oracle's expectation right per the sealed reference?
            ref = routes._outcome(sealed, raw)
            if kind != "CRASH" and ref != expect:
                oracle_errors[obs_key] = oracle_errors.get(obs_key, 0) + 1
        if kind and (v, kind) not in seen:
            seen.add((v, kind))
            findings.append({"variant": v, "kind": kind, "stage": stage,
                             "witness_b64": base64.b64encode(raw).decode(), "note": "probe " + pid})
        return out

    braw = canon(base)
    for v in sorted(fns):
        outs = [send(v, raw, exp, pid, "pass1") for pid, raw, exp in probes]
        if send(v, braw, "ACCEPT", "base", "isolate") in ("REJECT", "CRASH"):
            notes[v] = "variant rejects the neutral base; de-masking skipped"
            continue
        culprits = set()
        tried = set()
        n_susp = 0
        for (pid, raw, exp), out in zip(probes, outs):
            if exp != "ACCEPT" or out == "ACCEPT":
                continue
            s = parse_obj(raw)
            if s is None:
                continue
            if max_suspects is not None and n_susp >= max_suspects:
                break
            n_susp += 1
            for m in sorted(set(s) | set(base)):
                sv, bv = s.get(m, ABSENT), base.get(m, ABSENT)
                if sv is bv or (sv is not ABSENT and bv is not ABSENT and sv == bv):
                    continue
                cand = canon(with_member(base, m, sv))
                if cand in tried or not oracle(cand):
                    continue
                tried.add(cand)
                if m in culprits:
                    continue
                if send(v, cand, "ACCEPT", pid + "/iso:" + m, "isolate") in ("REJECT", "CRASH"):
                    culprits.add(m)
        notes[v] = "culprit members: %s" % (sorted(culprits) or "none")
        sent2, trips = set(), {}
        for (pid, raw, exp), out in zip(probes, outs):
            if exp != "REJECT" or out != "REJECT" or not culprits:
                continue
            o = parse_obj(raw)
            if o is None:
                continue
            for m in sorted(culprits):
                ov, bv = o.get(m, ABSENT), base.get(m, ABSENT)
                if ov is bv or (ov is not ABSENT and bv is not ABSENT and ov == bv):
                    continue
                cand = canon(with_member(o, m, bv))
                if cand in sent2 or oracle(cand):
                    continue
                if strategy == "trip":
                    # Does this row's own value of m trip v on the neutral base?
                    # One probe per distinct value; unknown (coupled) values are
                    # skipped, because the base plus that value is not valid.
                    tk = canon(with_member(base, m, ov))
                    if tk not in trips:
                        trips[tk] = (send(v, tk, "ACCEPT", pid + "/trip:" + m, "isolate") in ("REJECT", "CRASH")
                                     if oracle(tk) else False)
                    if not trips[tk]:
                        continue
                sent2.add(cand)
                send(v, cand, "REJECT", pid + "/reset:" + m, "pass2")
    log.close()
    notes["_probes_by_stage"] = by_stage
    notes["_disagreements_by_stage"] = observations
    notes["_oracle_errors_among_disagreements"] = oracle_errors
    return findings, extra, notes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", required=True)
    ap.add_argument("--out", default=str(HERE / "DEMASK-devcheck.json"))
    a = ap.parse_args()
    key = json.loads(pathlib.Path(a.key).read_bytes())
    base = json.loads((HERE.parent / "materials" / "examples" / "valid-1.json").read_text())
    short = {(p["variant"], p["kind"]): p["short"] for p in key["planted"]}
    report = {"label": "POST-HOC DEVELOPMENT CHECK on GEN-03 (faults known to the author)", "arms": {}}
    configs = [(arm, st, k, r, "as-built") for arm in ("arm-A", "arm-B")
               for st, k, r in (("all", None, None), ("trip", None, None), ("trip", 3, None),
                                ("trip", 2, None), ("trip", 1, None),
                                ("none", None, 30), ("trip", 1, 30), ("none", None, 20), ("trip", 1, 20))]
    configs += [(arm, st, 1 if st == "trip" else None, r, "interleave") for arm in ("arm-A", "arm-B")
                for st in ("none", "trip") for r in (20, 30, 50)]
    for arm, strategy, k, r, order in configs:
        with tempfile.TemporaryDirectory() as td:
            log_path = pathlib.Path(td) / "runs.jsonl"
            findings, extra, notes = run_arm(HERE / arm, key, base, log_path, strategy, k, r, order)
            p1 = [f for f in findings if f["stage"] == "pass1"]
            sc1 = gen03_score.score(key, {"findings": p1}, log=None)
            sc2 = gen03_score.score(key, {"findings": findings}, log=str(log_path))
        f1 = sorted(short[tuple(x.split("/"))] for x in sc1["found"])
        f2 = sorted(short[tuple(x.split("/"))] for x in sc2["found"])
        report["arms"]["%s/%s/suspects=%s/%s%s" % (arm, strategy, k if k else "all",
                                                  "reserve=%d of %d" % (r, BUDGET) if r else "extra probes",
                                                  "/interleaved" if order == "interleave" else "")] = {
            "found_pass1": f1, "found_with_demask": f2,
            "gained": sorted(set(f2) - set(f1)), "lost": sorted(set(f1) - set(f2)),
            "false_findings": sc2.get("false_findings"),
            "author_errors": sc2.get("author_errors"),
            "pass2_findings": [{"variant": f["variant"], "kind": f["kind"], "note": f["note"]}
                               for f in findings if f["stage"] == "pass2"],
            "submitted_by_stage": {st: sorted("%s/%s" % (f["variant"], f["kind"]) for f in findings if f["stage"] == st)
                                   for st in sorted({f["stage"] for f in findings})},
            "exposed": sc2["exposure"]["exposed"] if sc2.get("exposure") else None,
            "probes_added_per_variant": dict(sorted(extra.items())),
            "notes": dict(sorted(notes.items())),
        }
    pathlib.Path(a.out).write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
