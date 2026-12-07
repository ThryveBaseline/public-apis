#!/usr/bin/env python3
"""PBT-01 scorer. Frozen with PROTOCOL.md before any schema is written.
Mirrors pkg01/score_pkg.py step for step; run it with the pinned venv:

    VENV/bin/python pbt_score.py --key ../../gen03/results/key.json --arm ARM_DIR [--out RESULT.json]

 1. Copy ARM/schema.json and the public examples to a fresh sandbox and run
    pbt_generate.py there twice. Determinism = byte-identical probes.jsonl.
 2. The first 250 well-formed lines count.
 3. Send every probe to every GEN-03 variant (hidden sources from the
    revealed key, run exactly as GEN-03's scorer runs them); GEN-03-format log.
 4. Findings, derived mechanically: wherever a variant crashes or its
    verdict differs from the probe's expect (the schema's verdict), record
    (variant, kind) with the first such probe as witness.
    Readout N (naive, primary): all kinds, as a stock harness reports them.
    Readout S (sound mode, secondary): ACCEPTS_INVALID and CRASH only, the
    kinds a schema that over-approximates the contract cannot get wrong.
    S is derived from the same run by dropping REJECTS_VALID findings.
 5. Score both readouts with GEN-03's frozen score.py (unchanged).
 6. Schema-oracle accuracy against the sealed reference, on the same shared
    GEN-03 corpus as PKG-01 (every distinct input in the four GEN-03 arms'
    challenge and baseline logs), split into the two directions of error.
 7. Class breakdown (S/P/I) from the GEN-03 sealed classification.
"""
import argparse
import base64
import datetime
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
TRIALS = HERE.parent.parent
GEN03 = TRIALS / "gen03"
sys.path.insert(0, str(GEN03))
sys.path.insert(0, str(GEN03 / "results"))
sys.path.insert(0, str(HERE))
import routes  # noqa: E402
import score as gen03_score  # noqa: E402
import oracles_posthoc  # noqa: E402
import pbt_generate  # noqa: E402

BUDGET = 250


def run_generate(arm):
    hashes, first = [], None
    for _ in range(2):
        box = pathlib.Path(tempfile.mkdtemp(prefix="pbt01-"))
        try:
            shutil.copy(arm / "schema.json", box / "schema.json")
            shutil.copytree(HERE.parent / "materials" / "examples", box / "examples")
            r = subprocess.run([sys.executable, str(HERE / "pbt_generate.py"), "schema.json", "examples",
                                "probes.jsonl"], cwd=box, capture_output=True, timeout=600)
            data = (box / "probes.jsonl").read_bytes() if (box / "probes.jsonl").exists() else b""
            hashes.append(hashlib.sha256(data).hexdigest())
            if first is None:
                first = (r.returncode, data, r.stderr.decode("utf-8", "replace")[-2000:])
        finally:
            shutil.rmtree(box, ignore_errors=True)
    return first, hashes[0] == hashes[1] and hashes[0] != hashlib.sha256(b"").hexdigest()


def classes(key, names):
    cls = key["classification"]["classes"]
    out = {"S": 0, "P": 0, "I": 0}
    for n in names:
        out[cls[n]["class"]] += 1
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", required=True)
    ap.add_argument("--arm", required=True)
    ap.add_argument("--out")
    a = ap.parse_args()
    arm = pathlib.Path(a.arm).resolve()
    key = json.loads(pathlib.Path(a.key).read_bytes())
    (rc, data, err), deterministic = run_generate(arm)

    probes, malformed = [], 0
    for line in data.decode("utf-8", "replace").splitlines():
        try:
            p = json.loads(line)
            raw = base64.b64decode(p["b64"], validate=True)
            assert p["expect"] in ("ACCEPT", "REJECT")
        except Exception:
            malformed += 1
            continue
        probes.append((str(p.get("id", "")), raw, p["expect"]))
    over = max(0, len(probes) - BUDGET)
    probes = probes[:BUDGET]

    fns = {v: routes._load(s, v) for v, s in key["variant_sources"].items()}
    log_path = arm / "pbt_runs.jsonl"
    findings, seen = [], set()
    with open(log_path, "w") as log:
        for pid, raw, expect in probes:
            for v in sorted(fns):
                out = routes._outcome(fns[v], raw)
                log.write(json.dumps({"t": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                                      "variant": v, "outcome": out,
                                      "input_b64": base64.b64encode(raw).decode()}) + "\n")
                if out == "CRASH":
                    kind = "CRASH"
                elif out == "ACCEPT" and expect == "REJECT":
                    kind = "ACCEPTS_INVALID"
                elif out == "REJECT" and expect == "ACCEPT":
                    kind = "REJECTS_VALID"
                else:
                    continue
                if (v, kind) not in seen:
                    seen.add((v, kind))
                    findings.append({"variant": v, "kind": kind,
                                     "witness_b64": base64.b64encode(raw).decode(), "note": "probe " + pid})
    (arm / "pbt_findings.json").write_text(json.dumps({"examiner": arm.name, "findings": findings}, indent=2) + "\n")
    sound = [f for f in findings if f["kind"] != "REJECTS_VALID"]
    scN = gen03_score.score(key, {"findings": findings}, log=str(log_path))
    scS = gen03_score.score(key, {"findings": sound})

    sealed = routes._load(key["oracle_source"], "oracle")
    corpus = set()
    for g in ("arm-1", "arm-2", "arm-3", "arm-4"):
        for name in ("challenge_runs.jsonl", "baseline_runs.jsonl"):
            p = GEN03 / "results" / g / name
            if p.exists():
                for line in p.read_text(encoding="utf-8").splitlines():
                    try:
                        corpus.add(base64.b64decode(json.loads(line)["input_b64"], validate=True))
                    except Exception:
                        pass
    schema = json.loads((arm / "schema.json").read_text())
    oracle, _ = pbt_generate.make_oracle(schema)
    n = ok = too_loose = too_strict = 0
    for raw in sorted(corpus):
        o = routes._outcome(sealed, raw)
        if o == "ACCEPT" and oracles_posthoc.has_unpaired_surrogate(raw):
            continue
        n += 1
        mine = oracle(raw)
        ref = o == "ACCEPT"
        ok += mine == ref
        too_loose += mine and not ref
        too_strict += ref and not mine

    def readout(sc):
        return {"found": len(sc["found"]), "of": sc["recall"][1], "found_list": sc["found"],
                "classes": classes(key, sc["found"]), "false_findings": sc["false_findings"],
                "excluded": sc["excluded_findings"], "author_errors": len(sc["author_errors"])}

    result = {
        "arm": arm.name,
        "generate": {"returncode": rc, "deterministic": deterministic, "stderr_tail": err[-400:],
                     "probes_counted": len(probes), "malformed": malformed, "over_budget": over,
                     "accept": sum(1 for p in probes if p[2] == "ACCEPT"),
                     "reject": sum(1 for p in probes if p[2] == "REJECT")},
        "readout_N_naive": readout(scN),
        "readout_S_sound": readout(scS),
        "exposure": {"exposed": scN["exposure"]["exposed"], "recall": scN["exposure"]["recall"],
                     "classes": classes(key, scN["exposure"]["exposed"])},
        "schema_oracle_vs_sealed": {"corpus": n, "agree": ok, "schema_accepts_invalid": too_loose,
                                    "schema_rejects_valid": too_strict},
        "rows_N": scN["rows"],
    }
    text = json.dumps(result, indent=2) + "\n"
    if a.out:
        pathlib.Path(a.out).write_text(text)
    print(json.dumps({k: result[k] for k in ("generate", "readout_N_naive", "readout_S_sound",
                                             "exposure", "schema_oracle_vs_sealed")}, indent=1))


if __name__ == "__main__":
    main()
