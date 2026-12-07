#!/usr/bin/env python3
"""PKG-01 scorer. Frozen with PROTOCOL.md before any arm is launched.

    python3 score_pkg.py --key ../gen03/results/key.json --arm ARM_DIR [--out RESULT.json]

Steps, in order:
 1. Copy ARM/tool and the public materials to a fresh sandbox. Run
    `python3 tool/generate.py` there twice (cwd = sandbox, 120 s limit each).
    Determinism = the two probes.jsonl files are byte-identical.
 2. Read probes.jsonl from the first run. Only the first 250 well-formed
    lines count; the rest are recorded as over budget.
 3. Send every counted probe to every GEN-03 variant (the hidden sources
    from the revealed key, executed exactly as GEN-03's scorer executes them)
    and write a GEN-03-format log (variant, outcome, input_b64).
 4. Tool findings, derived mechanically as a product would derive them:
    wherever a variant crashes, or its verdict differs from the probe's
    "expect", record (variant, kind) with the first such probe as witness.
    These go into a GEN-03-format findings.json.
 5. Score with GEN-03's frozen score.py (unchanged): FOUND, author errors,
    false findings, and exposure from the log.
 6. Oracle accuracy: the arm's tool/oracle.py against the GEN-03 sealed
    reference on the shared GEN-03 corpus (results/oracles_posthoc.py
    corpus: every distinct input from the four GEN-03 arms' challenge and
    baseline logs).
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
GEN03 = HERE.parent / "gen03"
sys.path.insert(0, str(GEN03))
sys.path.insert(0, str(GEN03 / "results"))
import routes  # noqa: E402
import score as gen03_score  # noqa: E402
import oracles_posthoc  # noqa: E402

BUDGET = 250


def run_generate(arm):
    hashes, first = [], None
    for _ in range(2):
        box = pathlib.Path(tempfile.mkdtemp(prefix="pkg01-"))
        try:
            shutil.copytree(arm / "tool", box / "tool")
            for name in ("CONTRACT.md", "METHOD.md"):
                shutil.copy(HERE / "materials" / name, box / name)
            shutil.copytree(HERE / "materials" / "examples", box / "examples")
            r = subprocess.run([sys.executable, "tool/generate.py"], cwd=box, capture_output=True,
                               timeout=120)
            data = (box / "probes.jsonl").read_bytes() if (box / "probes.jsonl").exists() else b""
            hashes.append(hashlib.sha256(data).hexdigest())
            if first is None:
                first = (r.returncode, data, r.stderr.decode("utf-8", "replace")[-2000:])
        finally:
            shutil.rmtree(box, ignore_errors=True)
    return first, hashes[0] == hashes[1] and hashes[0] != hashlib.sha256(b"").hexdigest()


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
            expect = p["expect"]
            assert expect in ("ACCEPT", "REJECT")
        except Exception:
            malformed += 1
            continue
        probes.append((str(p.get("id", "")), raw, expect))
    over = max(0, len(probes) - BUDGET)
    probes = probes[:BUDGET]

    fns = {v: routes._load(s, v) for v, s in key["variant_sources"].items()}
    log_path = arm / "pkg_runs.jsonl"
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
                                     "witness_b64": base64.b64encode(raw).decode(),
                                     "note": "probe " + pid})
    fpath = arm / "pkg_findings.json"
    fpath.write_text(json.dumps({"examiner": arm.name, "findings": findings}, indent=2) + "\n")

    sc = gen03_score.score(key, {"findings": findings}, log=str(log_path))

    # oracle accuracy on the shared GEN-03 corpus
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
    box = pathlib.Path(tempfile.mkdtemp(prefix="pkg01o-"))
    shutil.copytree(arm / "tool", box / "tool")
    sys.path.insert(0, str(box / "tool"))
    oracle_ok = oracle_n = oracle_crash = 0
    try:
        import oracle as tool_oracle  # noqa: E402
        for raw in corpus:
            o = routes._outcome(sealed, raw)
            if o == "ACCEPT" and oracles_posthoc.has_unpaired_surrogate(raw):
                continue
            oracle_n += 1
            try:
                mine = bool(tool_oracle.verify(raw))
            except Exception:
                oracle_crash += 1
                continue
            oracle_ok += mine == (o == "ACCEPT")
        oracle_import = "ok"
    except Exception as e:
        oracle_import = "failed: %s" % e
    finally:
        sys.path.remove(str(box / "tool"))
        shutil.rmtree(box, ignore_errors=True)

    classes = {k: v["class"] for k, v in key["classification"]["classes"].items()}
    short = {(p["variant"], p["kind"]): p["short"] for p in key["planted"]}
    result = {
        "arm": arm.name,
        "generate_returncode": rc, "generate_stderr_tail": err if rc else "",
        "deterministic": deterministic,
        "probes_counted": len(probes), "probes_over_budget": over, "probes_malformed": malformed,
        "score": sc,
        "found_by_class": {},
        "exposed_by_class": {},
        "oracle": {"import": oracle_import, "agreement": "%d/%d" % (oracle_ok, oracle_n), "crashes": oracle_crash},
    }
    for field, src in (("found_by_class", sc["found"]), ("exposed_by_class", sc["exposure"]["exposed"])):
        for vk in src:
            v, k = vk.split("/")
            result[field].setdefault(classes.get(vk), []).append(short.get((v, k)))
        for c in result[field]:
            result[field][c] = sorted(result[field][c])
    out = a.out or str(arm / "RESULT.json")
    pathlib.Path(out).write_text(json.dumps(result, indent=2, sort_keys=True, default=str) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "score"}, indent=2, default=str))
    print("recall", sc["recall"], "false", sc["false_findings"], "author_errors", len(sc["author_errors"]),
          "exposure", sc["exposure"]["recall"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
