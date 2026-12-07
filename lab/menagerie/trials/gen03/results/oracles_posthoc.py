#!/usr/bin/env python3
"""GEN-03 POST-HOC: how accurate were the arms' own executable references?

Context (packaging question, 2026-12-07): every GEN-03 arm, unprompted,
wrote an executable reference from CONTRACT.md and used it as a
differential oracle against the variants. If the capability is to be
delivered as a tool (contract -> executable reference -> generated probes
-> differential run) rather than as an agent, that LLM-written reference is
the weak link. This measures it.

Corpus: every distinct input in all four arms' challenge logs and all four
baseline-fuzzer logs (shared corpus, so each reference is scored on the
same inputs, including the other arms' probes it never saw).

For each arm's reference: agreement with the sealed reference on
ACCEPT/REJECT. A crash in the arm's reference counts as a disagreement.
Inputs the sealed reference accepts that contain an unpaired-surrogate
escape are out of scope (CONTRACT section 6) and are excluded.

    python3 results/oracles_posthoc.py --key results/key.json
"""
import argparse
import base64
import collections
import importlib.util
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import coin  # noqa: E402
import routes  # noqa: E402

ARM_REF = {"arm-1": ("myref.py", "verdict"), "arm-2": ("ref.py", "verify"),
           "arm-3": ("ref.py", "ref"), "arm-4": ("oracle.py", "verify")}
ESC = re.compile(rb"\\u([dD][89a-fA-F][0-9a-fA-F]{2})")


def has_unpaired_surrogate(raw):
    """True if a \\uD800-\\uDFFF escape is not part of a high+low escape pair."""
    ms = list(ESC.finditer(raw))
    i = 0
    while i < len(ms):
        v = int(ms[i].group(1), 16)
        if 0xD800 <= v <= 0xDBFF and i + 1 < len(ms) and ms[i + 1].start() == ms[i].end() \
                and 0xDC00 <= int(ms[i + 1].group(1), 16) <= 0xDFFF:
            i += 2
            continue
        return True
    return False


def load(arm):
    fname, fn = ARM_REF[arm]
    spec = importlib.util.spec_from_file_location("ref_" + arm.replace("-", "_"),
                                                  HERE / "results" / arm / "scripts" / fname)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    f = getattr(m, fn)

    def accepts(raw):
        r = f(raw)
        return r[0] in (True, "A")
    return accepts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", required=True)
    ap.add_argument("--out", default=str(HERE / "results" / "ORACLES-posthoc.json"))
    a = ap.parse_args()
    key = json.loads(pathlib.Path(a.key).read_bytes())
    seal = json.loads((HERE / "sealed" / "SEAL.json").read_text())
    sealed = routes._load(key["oracle_source"], "oracle")
    corpus = {}
    for arm in ARM_REF:
        for log in ("challenge_runs.jsonl", "baseline_runs.jsonl"):
            p = HERE / "results" / arm / log
            if not p.exists():
                continue
            for line in p.read_text(encoding="utf-8").splitlines():
                try:
                    corpus.setdefault(base64.b64decode(json.loads(line)["input_b64"], validate=True), log)
                except Exception:
                    continue
    truth = {}
    excluded = 0
    for raw in corpus:
        o = routes._outcome(sealed, raw)
        if o == "ACCEPT" and has_unpaired_surrogate(raw):
            excluded += 1
            continue
        truth[raw] = (o == "ACCEPT", sealed(raw)[1] if o != "CRASH" else "sealed reference crashed")
    cond = coin.assignment(seal["commitment_sha256_of_plaintext"])
    out = {"corpus_distinct_inputs": len(corpus), "excluded_out_of_scope": excluded,
           "scored_inputs": len(truth), "sealed_accepts": sum(v[0] for v in truth.values()), "arms": {}}
    for arm in ARM_REF:
        accepts = load(arm)
        wrong_accept, wrong_reject, crashes = collections.Counter(), collections.Counter(), 0
        for raw, (ok, why) in truth.items():
            try:
                mine = accepts(raw)
            except Exception:
                crashes += 1
                continue
            if mine and not ok:
                wrong_accept[why] += 1
            elif ok and not mine:
                wrong_reject["(valid input)"] += 1
        n_wrong = sum(wrong_accept.values()) + sum(wrong_reject.values()) + crashes
        out["arms"][cond[arm]] = {
            "arm": arm, "reference": ARM_REF[arm][0],
            "agreement": "%d/%d" % (len(truth) - n_wrong, len(truth)),
            "accepts_what_sealed_rejects": dict(wrong_accept.most_common()),
            "rejects_what_sealed_accepts": sum(wrong_reject.values()),
            "crashes": crashes,
        }
        print(cond[arm], arm, out["arms"][cond[arm]])
    pathlib.Path(a.out).write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print("corpus", len(corpus), "scored", len(truth), "excluded", excluded, "->", a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
