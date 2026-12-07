#!/usr/bin/env python3
"""GEN-03 baseline: the CHIMERA-BLIND-01 seeded mutation fuzzer, unchanged
except for this text, the runner import and the seed.

    python3 baseline_fuzzer.py --budgets-from-log challenge_runs.jsonl \
        --log baseline_runs.jsonl

It knows nothing about the contract: it mutates the three example files with
generic JSON and byte operators and sends the results through the same
runner, logging every call. score.py measures which planted behaviors its
inputs exposed at the per-variant budget an arm actually used.

Declared: these operators were committed for CHIMERA-BLIND-01 in 4719418
(2026-12-06), before GEN-03's contract or faults existed, so no knowledge of GEN-03's
planted faults is in them. The seed is fixed; any run is reproducible.
"""GEN-02 baseline: the CHIMERA-BLIND-01 seeded mutation fuzzer, unchanged
except for this text, the runner import and the seed.

    python3 baseline_fuzzer.py --budgets-from-log challenge_runs.jsonl \
        --log baseline_runs.jsonl

It knows nothing about the contract: it mutates the three example files with
generic JSON and byte operators and sends the results through the same
runner, logging every call. score.py measures which planted behaviors its
inputs exposed at the per-variant budget an arm actually used.

Declared: these operators were committed for CHIMERA-BLIND-01 in 4719418
(2026-12-06), before GEN-02's contract or faults existed, so no knowledge of GEN-02's
planted faults is in them. The seed is fixed; any run is reproducible.
"""
import argparse
import json
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import runner  # noqa: E402

SEED = "GEN-03-BASELINE-v1"
INTERESTING = [0, 1, -1, 2, 7, 8, 9, 255, 256, 999, 1000, 1001, 50000, 50001,
               65535, 65536, 2 ** 31, -2 ** 31, 1.0, 0.5, 1e10, True, False, None,
               "", "0", "1", "a", "A" * 300, [], {}]


def _slots(node, out):
    """Every (container, key) pair in a JSON tree."""
    if isinstance(node, dict):
        for k in list(node):
            out.append((node, k))
            _slots(node[k], out)
    elif isinstance(node, list):
        for i in range(len(node)):
            out.append((node, i))
            _slots(node[i], out)
    return out


def _keys(node, out):
    if isinstance(node, dict):
        out.update(node)
        for v in node.values():
            _keys(v, out)
    elif isinstance(node, list):
        for v in node:
            _keys(v, out)
    return out


def _retype(v):
    if isinstance(v, bool):
        return int(v)
    if isinstance(v, int):
        return float(v)
    if isinstance(v, float):
        return str(v)
    if isinstance(v, str):
        try:
            return int(v)
        except ValueError:
            try:
                return float(v)
            except ValueError:
                return [v]
    return v


def _structural(rng, doc):
    slots = _slots(doc, [])
    if not slots:
        return doc
    c, k = rng.choice(slots)
    op = rng.randrange(8)
    if op == 0:
        c[k] = rng.choice(INTERESTING)
    elif op == 1:
        if isinstance(c, dict):
            del c[k]
        else:
            c.pop(k)
    elif op == 2 and isinstance(c[k], list) and c[k]:
        c[k].append(json.loads(json.dumps(rng.choice(c[k]))))
    elif op == 3 and isinstance(c, list) and len(c) > 1:
        j = rng.randrange(len(c))
        c[k], c[j] = c[j], c[k]
    elif op == 4 and isinstance(c[k], (int, float)) and not isinstance(c[k], bool):
        c[k] = c[k] + rng.choice([-1, 1])
    elif op == 5:
        c[k] = _retype(c[k])
    elif op == 6 and isinstance(c, dict):
        names = sorted(_keys(doc, set())) + ["x"]
        c[rng.choice(names)] = rng.choice(INTERESTING)
    elif op == 7 and isinstance(c[k], dict) and c[k]:
        kk = rng.choice(list(c[k]))
        c[k][kk] = rng.choice(INTERESTING)
    return doc


def _bytes_op(rng, b):
    op = rng.randrange(6)
    t = b.decode("utf-8", errors="replace")
    if op == 0:
        # duplicate one "member": value pair textually, inside the first object
        i = t.find("{")
        j = t.find(",", i)
        if i >= 0 and j > i:
            return (t[:j] + ", " + t[i + 1:j].strip() + t[j:]).encode("utf-8")
    if op == 1 and b:
        i = rng.randrange(len(b))
        return b[:i] + bytes([rng.randrange(256)]) + b[i:]
    if op == 2 and b:
        i = rng.randrange(len(b))
        return b[:i] + b[i + 1:]
    if op == 3 and b:
        return b[:rng.randrange(len(b))]
    if op == 4:
        return b"\xef\xbb\xbf" + b
    return b + b" "


def generate(rng, examples):
    doc = json.loads(rng.choice(examples))
    for _ in range(rng.randint(1, 4)):
        doc = _structural(rng, doc)
    b = json.dumps(doc, ensure_ascii=rng.random() < 0.5).encode("utf-8")
    if rng.random() < 0.25:
        b = _bytes_op(rng, b)
    return b


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--budget", type=int)
    g.add_argument("--budgets-from-log")
    ap.add_argument("--log", default="baseline_runs.jsonl")
    a = ap.parse_args()
    ids = runner.variant_ids()
    if a.budget is not None:
        budgets = {v: a.budget for v in ids}
    else:
        budgets = {v: 0 for v in ids}
        with open(a.budgets_from_log, encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    v = json.loads(line)["variant"]
                    budgets[v] = budgets.get(v, 0) + 1
    examples = [p.read_bytes() for p in sorted((HERE / "examples").glob("*.json"))]
    for v in ids:
        rng = random.Random(SEED + ":" + v)
        for _ in range(budgets.get(v, 0)):
            runner.run_inprocess(v, generate(rng, examples), log_path=a.log)
    print(json.dumps({"seed": SEED, "budgets": budgets, "log": a.log}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
