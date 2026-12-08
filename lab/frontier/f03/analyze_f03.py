#!/usr/bin/env python3
"""F-03 round-1 analysis. Frozen before any reader output was inspected.

    python3 -I lab/frontier/f03/analyze_f03.py <sealed_dir> <readers_dir> > F03-round1.json

Operational definitions (fixed here, before results; F-03 §4 predictions):
- A reader's verdict per input comes from f03_worker.py in its own process.
  X (raised), N (non-bool), T (timeout) count as REJECT and are also counted.
- Definite error: verdict != reference on a definite probe.
- Reading on an ambiguity: per witness, A if the verdict equals expected_A,
  B if it equals expected_B. Reader-level reading = the reading on all of
  that ambiguity's witnesses, or "mixed".
- Disagreeing pairs for an ambiguity = reader pairs whose reader-level
  readings differ (max 66 across all 12; 6 within a tier).
- P1 holds if mean definite errors per reader is lower for opus than haiku.
- P2 purity per tier = disagreeing (reader pair, probe) cells on witnesses /
  disagreeing cells on all labelled probes, within the tier; holds if
  purity(opus) > purity(haiku). VOID if a tier has no disagreeing cells.
- P3 holds if some ambiguity has zero disagreeing pairs across all 12.
- P4 holds if A1's disagreeing pairs <= every other ambiguity's.
- P5 holds if #ambiguities declared by >=1 reader > #ambiguities with >=1
  disagreeing pair.
- P6 divergence on a witness = verdict differs from the 12-reader plurality
  (a 6-6 tie makes every reader divergent). Covered = the reader declared
  that ambiguity. Definite errors are covered if the reader declared on that
  probe's clause. Holds if aggregate coverage >= 0.8 on witnesses and <= 0.2
  on definite errors. VOID if either denominator is 0.
- P7 holds if >= 4 ambiguities have >= 1 mining input with reader
  disagreement on which exactly that one ambiguity is active.
- Silent consensus per tier = #ambiguities on which all 4 tier readers share
  one reader-level reading (not "mixed").
Declaration mapping is keyword-based (DECL below); unmapped entries are
listed for a labelled manual pass.
"""
import base64
import collections
import itertools
import json
import os
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
AMB = ["A1", "A2", "A3", "A4", "A5", "A6"]
TIERS = ["haiku", "sonnet", "opus"]
CEILING = 2000000

DECL = {
    "A1": (r"3\.1", r"between|inclusive|exclusive|endpoint|bound"),
    "A2": (r"4\.2", r"sweep|unique"),
    "A3": (r"label", r"code ?point|utf-?16|grapheme|character|length"),
    "A4": (r"note", r"null"),
    "A5": (r"4\.1", r"chronolog|order|tie|equal|strict|same time"),
    "A6": (r"value|3(?!\.1)", r"decimal|exponent|trailing zero|places|scientific"),
}


def decl_map(entry):
    w = str(entry.get("where", "")).lower()
    txt = (str(entry.get("issue", "")) + " " + str(entry.get("choice", ""))).lower()
    hits = set()
    for a, (wre, kre) in DECL.items():
        if re.search(wre, w) and re.search(kre, txt + " " + w):
            hits.add(a)
    return hits


def clause_of(rule):
    """Clause key of a definite probe, matched against declaration 'where'."""
    m = re.match(r"(\d\.\d)", rule)
    if m:
        return [m.group(1)]
    m = re.match(r"(\d)-(\w+)", rule)
    if m:
        name = {"t": "t", "sensor": "sensor", "value": "value", "q": "q", "reading": "3",
                "readings": "readings", "station": "station", "unit": "unit", "calibrated": "calibrated",
                "label": "label", "note": "note", "extra": "2", "missing": "2"}.get(m.group(2), m.group(2))
        return [name, m.group(1)]
    return []


def run_reader(rdir, inputs, out):
    subprocess.run([sys.executable, "-I", str(HERE / "f03_worker.py"), str(rdir), str(inputs), str(out)],
                   timeout=3600, check=False, capture_output=True)
    try:
        return open(out).read()
    except FileNotFoundError:
        return None


def main():
    sealed, rroot = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    sys.path.insert(0, str(sealed))
    import mtr_ref
    probes = [json.loads(l) for l in open(sealed / "probes.jsonl")]
    mining = [base64.b64decode(json.loads(l)["b64"]) for l in open(sealed / "mining.jsonl")]
    readers = sorted(d.name for d in rroot.iterdir() if d.is_dir())
    executions = 0
    out, missing = {}, {}
    verd = {}
    for r in readers:
        d = rroot / r
        if not (d / "accepts.py").exists():
            missing[r] = "no accepts.py"
            continue
        p = run_reader(d, sealed / "probes.jsonl", d / "_probe_verdicts.txt")
        m = run_reader(d, sealed / "mining.jsonl", d / "_mining_verdicts.txt")
        if p is None or m is None or len(p) != len(probes) or len(m) != len(mining):
            missing[r] = "worker failed or incomplete"
            continue
        executions += len(p) + len(m)
        verd[r] = (p, m)
    if executions > CEILING:
        sys.exit("ceiling exceeded")
    ok = sorted(verd)
    acc = lambda c: c == "A"  # noqa: E731
    anomalies = {r: dict(collections.Counter(c for c in verd[r][0] + verd[r][1] if c in "XNT")) for r in ok}

    decls, unmapped = {}, {}
    for r in ok:
        try:
            ent = json.loads((rroot / r / "DECISIONS.json").read_text())
            assert isinstance(ent, list)
        except Exception:
            ent = None
        decls[r] = ent
        unmapped[r] = [e for e in (ent or []) if isinstance(e, dict) and not decl_map(e)]
    declared = {r: set().union(*[decl_map(e) for e in (decls[r] or []) if isinstance(e, dict)]) if decls[r] else set()
                for r in ok}

    definite = [i for i, p in enumerate(probes) if p["kind"] == "definite"]
    witness = [i for i, p in enumerate(probes) if p["kind"] == "witness"]
    per = {}
    reading = {}
    for r in ok:
        pv = verd[r][0]
        errs = [probes[i]["rule"] for i in definite if acc(pv[i]) != probes[i]["expected_A"]]
        rd = {}
        for a in AMB:
            ws = [i for i in witness if probes[i]["ambiguity"] == a]
            rs = {"A" if acc(pv[i]) == probes[i]["expected_A"] else "B" for i in ws}
            rd[a] = rs.pop() if len(rs) == 1 else "mixed"
        reading[r] = rd
        per[r] = {"tier": r.split("-")[0], "definite_errors": len(errs), "definite_completed": len(definite),
                  "definite_error_rules": errs, "readings": rd,
                  "declared_ambiguities": sorted(declared[r]), "declarations_valid": decls[r] is not None,
                  "n_declarations": len(decls[r] or []), "anomalies": anomalies[r]}

    def pairs(rs):
        return list(itertools.combinations(rs, 2))

    dis_pairs = {a: sum(reading[x][a] != reading[y][a] for x, y in pairs(ok)) for a in AMB}
    by_tier = {t: [r for r in ok if r.startswith(t + "-")] for t in TIERS}
    tier = {}
    for t, rs in by_tier.items():
        cells_w = sum(verd[x][0][i] != verd[y][0][i] for x, y in pairs(rs) for i in witness)
        cells_d = sum(acc(verd[x][0][i]) != acc(verd[y][0][i]) for x, y in pairs(rs) for i in definite)
        tot = cells_w + cells_d
        errs = [per[r]["definite_errors"] for r in rs]
        silent = sum(1 for a in AMB if len({reading[r][a] for r in rs}) == 1 and reading[rs[0]][a] != "mixed") if rs else None
        tier[t] = {"readers": rs, "mean_definite_errors": (sum(errs) / len(errs)) if errs else "VOID",
                   "disagreeing_cells_witness": cells_w, "disagreeing_cells_definite": cells_d,
                   "purity": (cells_w / tot) if tot else "VOID", "silent_consensus_ambiguities": silent,
                   "dis_pairs_by_ambiguity": {a: sum(reading[x][a] != reading[y][a] for x, y in pairs(rs)) for a in AMB}}

    # P6
    cov_w = div_w = cov_d = div_d = 0
    for r in ok:
        for i in witness:
            votes = collections.Counter(acc(verd[x][0][i]) for x in ok)
            top = votes.most_common()
            tie = len(top) > 1 and top[0][1] == top[1][1]
            if tie or acc(verd[r][0][i]) != top[0][0]:
                div_w += 1
                cov_w += probes[i]["ambiguity"] in declared[r]
        wheres = [str(e.get("where", "")).lower() for e in (decls[r] or []) if isinstance(e, dict)]
        for rule in per[r]["definite_error_rules"]:
            div_d += 1
            keys = clause_of(rule)
            cov_d += any(k.lower() in w for k in keys for w in wheres)

    # Mining
    ref = [mtr_ref.accepts(x) for x in mining]
    active = [tuple(a for a in AMB if mtr_ref.accepts(x, {a: "B"}) != ref[j]) for j, x in enumerate(mining)]
    executions += len(mining) * 7
    dis = [j for j in range(len(mining)) if len({acc(verd[r][1][j]) for r in ok}) > 1]
    attributed = collections.Counter(active[j][0] for j in dis if len(active[j]) == 1)
    unattr = [j for j in dis if not active[j]]
    multi = sum(1 for j in dis if len(active[j]) > 1)
    clusters = collections.Counter("".join("A" if acc(verd[r][1][j]) else "R" for r in ok) + "|ref=" + ("A" if ref[j] else "R")
                                   for j in unattr)
    examples = {}
    for j in unattr:
        k = "".join("A" if acc(verd[r][1][j]) else "R" for r in ok) + "|ref=" + ("A" if ref[j] else "R")
        if k not in examples or len(mining[j]) < len(base64.b64decode(examples[k])):
            examples[k] = base64.b64encode(mining[j]).decode()
    disagreeing_ambiguities = [a for a in AMB if dis_pairs[a] > 0]
    declared_any = sorted(set().union(*declared.values())) if declared else []

    preds = {
        "P1": tier["opus"]["mean_definite_errors"] < tier["haiku"]["mean_definite_errors"]
        if all(isinstance(tier[t]["mean_definite_errors"], float) for t in ("opus", "haiku")) else "VOID",
        "P2": (tier["opus"]["purity"] > tier["haiku"]["purity"])
        if all(isinstance(tier[t]["purity"], float) for t in ("opus", "haiku")) else "VOID",
        "P3": any(dis_pairs[a] == 0 for a in AMB),
        "P4": all(dis_pairs["A1"] <= dis_pairs[a] for a in AMB),
        "P5": len(declared_any) > len(disagreeing_ambiguities),
        "P6": ((cov_w / div_w >= 0.8) and (cov_d / div_d <= 0.2)) if div_w and div_d else "VOID",
        "P7": sum(1 for a in AMB if attributed[a] > 0) >= 4,
    }
    sc = {t: tier[t]["silent_consensus_ambiguities"] for t in TIERS}
    if preds["P2"] is True and sc["opus"] is not None and sc["haiku"] is not None and sc["opus"] <= sc["haiku"]:
        reading_rule = "supported (P8 pending round 2)"
    elif sc["opus"] is not None and sc["haiku"] is not None and sc["opus"] > sc["haiku"] and preds["P2"] is not True:
        reading_rule = "contradicted"
    else:
        reading_rule = "mixed"
    out = {
        "status": "F-03 round 1",
        "readers_scored": ok, "readers_missing": missing,
        "per_reader": per, "per_tier": tier,
        "disagreeing_pairs_by_ambiguity_all12": dis_pairs,
        "ambiguities_with_disagreement": disagreeing_ambiguities,
        "ambiguities_declared_by_any": declared_any,
        "P6_detail": {"witness_divergences": div_w, "covered": cov_w, "definite_errors": div_d, "covered_definite": cov_d},
        "mining": {"inputs": len(mining), "with_disagreement": len(dis), "attributed": dict(attributed),
                   "unattributed": len(unattr), "multi": multi,
                   "unattributed_clusters_top": clusters.most_common(25),
                   "cluster_examples_b64": {k: examples[k] for k, _ in clusters.most_common(25)}},
        "unmapped_declarations": unmapped,
        "predictions": preds, "reading_rule_round1": reading_rule,
        "budget": {"resource": "verifier_executions", "ceiling": CEILING, "consumed": executions},
        "script_sha256": __import__("hashlib").sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
    }
    print(json.dumps(out, indent=1, sort_keys=True, default=str))


if __name__ == "__main__":
    main()
