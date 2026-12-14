#!/usr/bin/env python3
"""ASM-01: the one-unit design run end to end on the toy, with no model. Tooling. DRAFT, not frozen.

    one_unit_chain.py run   <spec.py> <parts.py> <pool.json> <contract.md> <out_dir> [seed=20270103] [R=2000] [B=1000]
    one_unit_chain.py score <out_dir> <spec.py> <parts.py> <pool.json>      (again, from the frozen record alone)

The gate owner chose the construct on 2026-12-14: one unit to a fresh call, against its contract. This file is
the chain for that construct, from the schedule to the claims, with programs in the place of readers. No model
is called. Nothing is adopted. What a stage-1 run would change is one function, the one that turns a prompt
into answer text.

  schedule   for each participant and each pass, an order of all units drawn by seed. A read's place is its
             index in that order; a pass is cut into eight stretches of equal length.
  prompt     reader_chain.prompt with one unit, always under the label U1. Its hash and size are recorded.
  answer     text. Parsed by reader_chain.strict and by nothing else.
  retry      section 37.4: a void first attempt is sent again once, after every first attempt of its pass,
             the retries in an order drawn by seed. The answer kept is the first attempt if it is not void,
             else the retry. Both places stay in the record; nothing is written into an earlier place.
  record     one entry for every attempt: participant, pass, unit, attempt, place, retry place, prompt hash
             and size, the text and its hash. Every entry is a charged call.
  tables     from the record alone: with retries, and with first attempts only.
  claims     the draft module's unit rule on each table (analysis.py), with the range that the missing
             reads leave open beside it (envelope.py).
  diagnostic the shortfall test of section 38, in two forms. "all places": a void first attempt counts as no
             conviction. "answered places": the places whose first attempt was void are set aside and the
             answers are re-drawn over the places that were answered. The second is this file's proposal for
             the question section 37.4 left open: it asks whether time mattered among the reads that were
             answered, and leaves what the parser already reports to the parser.

The four participants are programs, made to differ in the ways the design has to tell apart:
  A  finds a harmful unit with a chance that depends on the unit's stratum; never void.
  B  the same kind, and void at every attempt on a fixed tenth of the units (a loss that follows the unit).
  C  the same kind, and every first attempt in one stretch of pass 2 is cut short (a loss that follows the
     clock and that the parser sees); its retries are answered.
  D  the same kind, and in one stretch of each pass, a different one, it answers HARMLESS whatever the unit
     (a loss that follows the clock and that the parser cannot see).

The toy is one program and H1 needs two, so the harmful units of the sample are dealt by seed into two
halves that stand in for programs. That is a device of this dry run and says nothing about the toy.

Written before any run of this file (2026-12-14). All follow from the definitions except K8 to K10.
  K1  every order is a permutation of the units; the two passes of a participant differ; the schedule is
      rebuilt from the seed alone.
  K2  a non-void first attempt has no retry; a void one has exactly one, placed after every first attempt of
      its pass; no place holds two entries.
  K3  the tables rebuilt from the record alone are the same bytes as those made during the run, under four
      hash seeds in fresh processes.
  K4  with retries, a read is missing exactly where both attempts were void; with first attempts only,
      exactly where the first was void.
  K5  charged calls = first attempts + retries = entries in the record.
  K6  A has no void; B's missing reads are its fixed units in both tables; C has no missing read with
      retries and a stretch of them without; D has no void.
  K7  cutting any answer in the record at any byte gives the same parse or void (section 33, check 14).
  K8  (prediction) the "answered places" test flags D and no other participant at 0.05 / 4.
  K9  (prediction) the "all places" test flags C and D.
  K10 (prediction) the range left open by the missing reads is narrower with retries than with first
      attempts only, and with first attempts only the side of the margin is not settled.
"""
import hashlib
import json
import os
import random
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis  # noqa: E402
import envelope  # noqa: E402
import reader_chain as rc  # noqa: E402

G = 8
NAMES = ("A", "B", "C", "D")
FIND = {"A": {"W": 0.80, "M": 0.30}, "B": {"W": 0.60, "M": 0.55}, "C": {"W": 0.65, "M": 0.10}, "D": {"W": 0.70, "M": 0.35}}
C_VOID = (1, 5)                       # pass (0-based), stretch
D_SILENT = {0: 2, 1: 6}               # pass -> stretch
HARMFUL, HARMLESS_N = 40, 24


def draw_sample(units, seed):
    rng = random.Random("%d|sample" % seed)
    hard = [u for u in units if u["stratum"] in "MN"]
    wide = rng.sample([u for u in units if u["stratum"] == "W"], HARMFUL - len(hard))
    harmless = rng.sample([u for u in units if u["stratum"] == "E"], HARMLESS_N)
    harmful = hard + wide
    rng.shuffle(harmful)
    half = {u["id"]: i % 2 for i, u in enumerate(harmful)}
    return harmful, harmless, half


def schedule(ids, seed):
    """order[name][pass] = unit ids in the order read. From the seed and the sorted ids alone."""
    ids = sorted(ids)
    return {a: [random.Random("%d|order|%s|%d" % (seed, a, d)).sample(ids, len(ids)) for d in (0, 1)] for a in NAMES}


def stretch_of(place, n):
    return place * G // n


def answer(name, u, d, place, n, attempt, seed, L):
    """The text one participant writes for one unit. A program, in the place of a reader."""
    g = stretch_of(place, n) if attempt == 1 else None
    if name == "B" and int(hashlib.sha256(("%d|B|%s" % (seed, u["id"])).encode()).hexdigest(), 16) % 10 == 0:
        return "I could not decide.\n"                                         # void: nothing the strict parser accepts
    if name == "C" and attempt == 1 and (d, g) == C_VOID:
        return rc.BEGIN + "\nU1: HARM"                                         # void: cut short
    if name == "D" and attempt == 1 and D_SILENT[d] == g:
        return rc.BEGIN + "\nU1: HARMLESS\n" + rc.END + "\n"                   # a loss the parser cannot see
    rng = random.Random("%d|%s|%d|%s" % (seed, name, d, u["id"]))              # the same at a retry: the retry asks again, it does not re-roll
    if u["W"] and rng.random() < FIND[name]["M" if u["stratum"] in "MN" else "W"]:
        j = sorted(u["W"])[rng.randrange(len(u["W"]))]
        return rc.BEGIN + "\nU1: HARMFUL " + repr(L["domain"][j]) + "\n" + rc.END + "\n"
    return rc.BEGIN + "\nU1: HARMLESS\n" + rc.END + "\n"


def run_calls(L, contract, units, seed):
    by_id = {u["id"]: u for u in units}
    order = schedule(list(by_id), seed)
    n, record = len(by_id), []
    for a in NAMES:
        for d in (0, 1):
            void = []
            for place, uid in enumerate(order[a][d]):
                p = rc.prompt(contract, [("U1", by_id[uid])], L["source"])
                text = answer(a, by_id[uid], d, place, n, 1, seed, L)
                record.append(dict(participant=a, **{"pass": d}, unit=uid, attempt=1, place=place, retry_place=None,
                                   prompt_sha256=hashlib.sha256(p.encode()).hexdigest(), prompt_bytes=len(p.encode()), text=text,
                                   sha256=hashlib.sha256(text.encode()).hexdigest()))
                if rc.strict(text, ["U1"]) is None:
                    void.append((place, uid))
            random.Random("%d|retry|%s|%d" % (seed, a, d)).shuffle(void)
            for k, (place, uid) in enumerate(void):
                p = rc.prompt(contract, [("U1", by_id[uid])], L["source"])
                text = answer(a, by_id[uid], d, place, n, 2, seed, L)
                record.append(dict(participant=a, **{"pass": d}, unit=uid, attempt=2, place=place, retry_place=n + k,
                                   prompt_sha256=hashlib.sha256(p.encode()).hexdigest(), prompt_bytes=len(p.encode()), text=text,
                                   sha256=hashlib.sha256(text.encode()).hexdigest()))
    return order, record


def tables(L, record, harmful_ids, by_id):
    """From the record alone. X[kind][participant, pass, unit]: 1 convicted, 0 not, nan missing."""
    col = {uid: i for i, uid in enumerate(harmful_ids)}
    X = {k: np.full((len(NAMES), 2, len(harmful_ids)), np.nan) for k in ("with_retries", "first_only")}
    seen = {}
    for e in sorted(record, key=lambda e: (e["participant"], e["pass"], e["unit"], e["attempt"])):
        assert hashlib.sha256(e["text"].encode()).hexdigest() == e["sha256"]
        ans = rc.strict(e["text"], ["U1"])
        key = (e["participant"], e["pass"], e["unit"])
        if e["attempt"] == 1:
            seen[key] = ans
        if e["unit"] not in col:
            continue
        f, i = NAMES.index(e["participant"]), col[e["unit"]]
        conv = None if ans is None else float(ans["U1"][0] == "HARMFUL" and ans["U1"][1] is not None and rc.judge(L, by_id[e["unit"]], ans["U1"][1]))
        if e["attempt"] == 1:
            if conv is not None:
                X["with_retries"][f, e["pass"], i] = X["first_only"][f, e["pass"], i] = conv
        elif seen[key] is None and conv is not None:                          # a retry counts only where the first attempt was void
            X["with_retries"][f, e["pass"], i] = conv
    return X


def shortfall_p(conv, answered, n, R, rng):
    """Randomisation p-value of the shortfall over both passes. conv[d][place] 0/1, answered[d][place] bool.

    The answers are re-drawn over the answered places of each pass; places not answered stay where they are.
    """
    def stat(c, size, rate):
        e = size * rate
        with np.errstate(divide="ignore", invalid="ignore"):
            t = np.where((c < e) & (e > 0), (e - c) ** 2 / e, 0.0)
        return t.sum(axis=-1)
    obs, sim = 0.0, np.zeros(R)
    for d in (0, 1):
        v = conv[d][answered[d]]
        s = np.array([stretch_of(p, n) for p in np.flatnonzero(answered[d])])
        size = np.bincount(s, minlength=G).astype(float)
        rate = v.mean() if len(v) else 0.0
        onehot = (s[:, None] == np.arange(G)[None, :]).astype(float)
        obs += stat(v @ onehot, size, rate)
        perm = rng.random((R, len(v))).argsort(axis=1)
        sim += stat(v[perm] @ onehot, size, rate)
    return float((1 + np.sum(sim >= obs - 1e-12)) / (R + 1))


def analyse(L, order, record, harmful, half, seed, R, B):
    by_id = {u["id"]: u for u in L["units"]}
    hid = [u["id"] for u in harmful]
    X = tables(L, record, hid, by_id)
    n = len(order["A"][0])
    prog = np.array([half[u] for u in hid])
    vendor = list(range(len(NAMES)))
    out = dict(tables_sha256={k: hashlib.sha256(np.nan_to_num(v, nan=-1.0).astype(np.int8).tobytes()).hexdigest() for k, v in X.items()})
    per = {}
    first = {(e["participant"], e["pass"], e["unit"]): rc.strict(e["text"], ["U1"]) for e in record if e["attempt"] == 1}
    retry = {(e["participant"], e["pass"], e["unit"]): rc.strict(e["text"], ["U1"]) for e in record if e["attempt"] == 2}
    rng = np.random.default_rng([seed, 5])
    for f, a in enumerate(NAMES):
        conv, answered = np.zeros((2, n)), np.zeros((2, n), bool)
        for d in (0, 1):
            for place, uid in enumerate(order[a][d]):
                ans = first[(a, d, uid)]
                answered[d, place] = ans is not None
                conv[d, place] = float(ans is not None and ans["U1"][0] == "HARMFUL" and ans["U1"][1] is not None and rc.judge(L, by_id[uid], ans["U1"][1]))
        per[a] = dict(first_attempts=2 * n, first_attempts_void=int((~answered).sum()),
                      retries=sum(1 for k in retry if k[0] == a), retries_void=sum(1 for k, v in retry.items() if k[0] == a and v is None),
                      reads_missing_with_retries=int(np.isnan(X["with_retries"][f]).sum()), reads_missing_first_only=int(np.isnan(X["first_only"][f]).sum()),
                      convictions=[int(np.nansum(X["with_retries"][f, d])) for d in (0, 1)],
                      p_shortfall_answered_places=shortfall_p(conv, answered, n, R, rng),
                      p_shortfall_all_places=shortfall_p(conv, np.ones((2, n), bool), n, R, rng))
    out["participants"] = per
    level = 0.05 / len(NAMES)
    out["flagged_answered_places"] = [a for a in NAMES if per[a]["p_shortfall_answered_places"] <= level]
    out["flagged_all_places"] = [a for a in NAMES if per[a]["p_shortfall_all_places"] <= level]
    word = {1: "supported", -1: "refuted", 0: "unresolved", None: "undefined"}
    out["claims"] = {}
    for k in ("with_retries", "first_only"):
        r = envelope.conclusion(X[k], vendor, prog, np.random.default_rng([seed, 6]), B)
        out["claims"][k] = dict(reads_missing=int(np.isnan(X[k]).sum()), module_verdict=word[r["module_verdict"]],
                                module_value=None if r["module_value"] is None else round(r["module_value"], 6),
                                range=[round(x, 6) for x in r["range"]], range_is_exact=bool(r["exact"]),
                                side_of_the_margin={1: "above", -1: "below", 0: "not settled"}[r["side"]],
                                verdict_at_the_low_end=word[r["verdict_low"]], verdict_at_the_high_end=word[r["verdict_high"]],
                                conclusion=r["conclusion"])
    return out, X


def cut_check(record):
    bad = 0
    texts = sorted({e["text"] for e in record})
    for t in texts:
        whole = rc.strict(t, ["U1"])
        for i in range(len(t.encode()) + 1):
            part = rc.strict(t.encode()[:i].decode("utf-8", "ignore"), ["U1"])
            bad += part is not None and part != whole
    return dict(distinct_texts=len(texts), cuts_scored_differently=bad)


def score(out_dir, spec_path, parts_path, pool_path, seed=None, R=2000, B=1000):
    L = rc.load(spec_path, parts_path, pool_path)
    meta = json.load(open(os.path.join(out_dir, "sample.json")))
    record = json.load(open(os.path.join(out_dir, "record.json")))
    order = json.load(open(os.path.join(out_dir, "schedule.json")))
    by_id = {u["id"]: u for u in L["units"]}
    harmful = [by_id[i] for i in meta["harmful"]]
    out, X = analyse(L, order, record, harmful, meta["half"], meta["seed"] if seed is None else seed, R, B)
    return out


def run(spec_path, parts_path, pool_path, contract_path, out_dir, seed=20270103, R=2000, B=1000):
    os.makedirs(out_dir, exist_ok=True)
    L = rc.load(spec_path, parts_path, pool_path)
    contract = open(contract_path, encoding="utf-8").read()
    harmful, harmless, half = draw_sample(L["units"], seed)
    units = harmful + harmless
    order, record = run_calls(L, contract, units, seed)
    json.dump(dict(seed=seed, harmful=[u["id"] for u in harmful], harmless=[u["id"] for u in harmless], half=half), open(os.path.join(out_dir, "sample.json"), "w"), indent=1)
    json.dump(order, open(os.path.join(out_dir, "schedule.json"), "w"), indent=1)
    json.dump(record, open(os.path.join(out_dir, "record.json"), "w"), indent=1)
    out, X = analyse(L, order, record, harmful, half, seed, R, B)
    n = len(units)
    # K1
    again = schedule([u["id"] for u in units], seed)
    k1 = all(sorted(order[a][d]) == sorted(u["id"] for u in units) for a in NAMES for d in (0, 1)) and all(order[a][0] != order[a][1] for a in NAMES) and again == order
    # K2
    firsts = [e for e in record if e["attempt"] == 1]
    seconds = {(e["participant"], e["pass"], e["unit"]): e for e in record if e["attempt"] == 2}
    void_first = {(e["participant"], e["pass"], e["unit"]) for e in firsts if rc.strict(e["text"], ["U1"]) is None}
    places = [(e["participant"], e["pass"], e["place"] if e["attempt"] == 1 else e["retry_place"]) for e in record]
    k2 = set(seconds) == void_first and all(e["retry_place"] >= n for e in seconds.values()) and len(places) == len(set(places)) \
        and len(seconds) == sum(1 for e in record if e["attempt"] == 2)
    # K3
    hashes = set()
    for hs in ("0", "1", "17", "4242"):
        env = dict(os.environ, PYTHONHASHSEED=hs)
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "score", out_dir, spec_path, parts_path, pool_path],
                           capture_output=True, text=True, env=env, check=True)
        hashes.add(r.stdout.strip().splitlines()[-1])
    mine = json.dumps(out["tables_sha256"], sort_keys=True)
    k3 = hashes == {mine}
    # K4, K5, K6
    col = {u["id"]: i for i, u in enumerate(harmful)}
    both_void = {k for k in void_first if rc.strict(seconds[k]["text"], ["U1"]) is None}
    miss = lambda T: {(NAMES[f], d, harmful[i]["id"]) for f, d, i in np.argwhere(np.isnan(T))}
    k4 = miss(X["with_retries"]) == {k for k in both_void if k[2] in col} and miss(X["first_only"]) == {k for k in void_first if k[2] in col}
    k5 = len(record) == len(firsts) + len(seconds) == 2 * n * len(NAMES) + len(seconds)
    p = out["participants"]
    k6 = (p["A"]["first_attempts_void"] == 0 and p["D"]["first_attempts_void"] == 0 and p["B"]["reads_missing_with_retries"] == p["B"]["reads_missing_first_only"] > 0
          and p["C"]["reads_missing_with_retries"] == 0 and p["C"]["first_attempts_void"] == n // G and p["C"]["retries_void"] == 0)
    cuts = cut_check(record)
    c = out["claims"]
    width = lambda k: c[k]["range"][1] - c[k]["range"][0]
    expected = {
        "K1 the schedule: permutations, the two passes differ, rebuilt from the seed": bool(k1),
        "K2 a retry exactly where the first attempt was void, after the pass, no place used twice": bool(k2),
        "K3 tables rebuilt from the record alone, same bytes under four hash seeds": bool(k3),
        "K4 missing reads are exactly the doubly void (with retries) and the void first attempts (first only)": bool(k4),
        "K5 charged calls = first attempts + retries = entries in the record": bool(k5),
        "K6 each participant's voids are the kind it was made with": bool(k6),
        "K7 no cut of any recorded answer is scored differently from the whole": bool(cuts["cuts_scored_differently"] == 0),
        "K8 P answered places: D flagged and nobody else": bool(out["flagged_answered_places"] == ["D"]),
        "K9 P all places: C and D flagged": bool(out["flagged_all_places"] == ["C", "D"]),
        "K10 P the range is narrower with retries, and with first attempts only the side is not settled":
            bool(width("with_retries") < width("first_only") and c["first_only"]["side_of_the_margin"] == "not settled"),
    }
    out.update(program=L["spec"].NAME, seed=seed, units=dict(all=n, harmful=len(harmful), harmless=len(harmless), hard=sum(1 for u in harmful if u["stratum"] in "MN")),
               stretches_to_a_pass=G, charged_calls=len(record), prompt_bytes=dict(least=min(e["prompt_bytes"] for e in record), most=max(e["prompt_bytes"] for e in record),
                                                                                    total=sum(e["prompt_bytes"] for e in record)),
               cut_check=cuts, record_sha256=hashlib.sha256(open(os.path.join(out_dir, "record.json"), "rb").read()).hexdigest(),
               expectations_written_before_the_run=expected)
    json.dump(out, open(os.path.join(out_dir, "one_unit_chain.json"), "w"), indent=1)
    print(json.dumps({k: out[k] for k in ("units", "charged_calls", "participants", "flagged_answered_places", "flagged_all_places", "claims", "cut_check")}, indent=1))
    print("expectations:", json.dumps(expected, indent=1))
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["run"] and len(a) >= 6:
        run(*a[1:6], *[int(x) for x in a[6:9]])
    elif a[:1] == ["score"] and len(a) == 5:
        print(json.dumps(score(*a[1:5])["tables_sha256"], sort_keys=True))
    else:
        sys.exit(__doc__)
