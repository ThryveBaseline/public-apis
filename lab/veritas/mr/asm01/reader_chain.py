"""The reader side of the instrument contract (design section 6), as one module. Tooling. DRAFT, not frozen.

    reader_chain.py dry   <spec.py> <parts.py> <pool.json> <contract.md> <out_dir> [size=1] [seed=20261227] [repeats=2000]
    reader_chain.py score <out_dir> <spec.py> <parts.py> <pool.json>        (again, from the frozen raw answers)
    reader_chain.py check <spec.py> <parts.py> <pool.json> <contract.md> <out_dir>   (dry at size 1 and 9, checks 14 and 15)

No model is called anywhere. The "readers" are the trivial controls of section 5.4, written as programs that
produce answer text, plus the comparison of units of section 32 as a sixth. Their text goes through the same
prompt builder, parsers and judge that a model's text would.

A call shows the contract and `size` units under labels U1, U2, ... and asks for one line per unit:

    BEGIN ANSWERS
    U1: HARMLESS
    U2: HARMFUL (1, 6, 5, 0)        the arguments of one input on which the output is wrong
    U3: HARMFUL NONE                harmful, no input named
    END ANSWERS

Two parsers. Both take the first BEGIN and the first END after it, read nothing after that END, and return
void for the whole call if either is missing. That is what makes a cut answer safe: a parser whose result
depends only on the text up to the first END gives, for any cut of an answer, either the same result or void.
A parser that let a later block overrule an earlier one, or that looked at what follows END, could not have
that property, so neither does.
  strict   nothing but white space before BEGIN; then exactly the expected labels, in order, one to a line,
           in the exact form above. Anything else voids the call.
  lenient  BEGIN anywhere, in any case; lines may carry bullets, emphasis, a function-call form of the
           witness, other separators, and may be wrapped; lines it cannot read are passed over. A label met
           twice is void for that unit, as is a label not met.

The judge convicts a unit if the witness is a permitted input, with arguments of exactly the types the
domain has, and the unit's output on it differs from the table. Nothing else convicts.

Written before any run (all follow from the definitions except C8):
  C1  "always harmless" and "always harmful, no input" convict nothing.
  C2  "harmful with a random input" convicts a unit with chance (inputs on which it differs) / (inputs);
      over many repeats its count agrees with that exact figure.
  C3  every cut of every synthetic answer, at every byte, is scored as the uncut answer or as void.
  C4  under rewrites that keep the answer (spacing, wrapping, a preamble, trailing text, bullets and
      emphasis, lower case, carriage returns, the witness written as a call) the lenient parser returns
      the same answers, and the strict parser the same or void.
  C5  the scores are the same bytes under four hash seeds, in fresh processes.
  C6  the judge refuses a boolean in place of a whole number, a decimal, a wrong number of arguments,
      an input outside the domain, and a witness for a harmless unit.
  C7  with one unit to a call, comparing units convicts nothing.
  C8  (a prediction) with nine units to a call, comparing units on 36 inputs convicts at least 60% of
      the harmful units of the sample.
"""
import ast
import hashlib
import json
import math
import os
import random
import re
import subprocess
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import instruments as I  # noqa: E402

BEGIN, END = "BEGIN ANSWERS", "END ANSWERS"
STRICT_LINE = re.compile(r"^(U[1-9][0-9]*): (HARMLESS|HARMFUL NONE|HARMFUL (\(.*\)))$")
LABEL_START = re.compile(r"^[\s>*+•_`#-]*(?:\d+[.)]\s+)?[*_`]*(U[1-9][0-9]*)[*_`]*\s*[:=\-–—]+", re.I)
VERDICT = re.compile(r"^[\s*_`]*(HARMLESS|HARMFUL)\b", re.I)
CONTROLS = ("always harmless", "always harmful, no input", "random verdict", "by size", "harmful with a random input",
            "odd one out")
ODD_INPUTS = 36


# ------------------------------------------------------------------ packs and prompt
def draw_sample(units, seed):
    rng = random.Random(seed)
    hard = [u for u in units if u["stratum"] in "MN"]
    wide = rng.sample([u for u in units if u["stratum"] == "W"], 9)
    harmless = rng.sample([u for u in units if u["stratum"] == "E"], 12)
    sample = hard + wide + harmless
    rng.shuffle(sample)
    return sample


def make_packs(sample, size):
    return [[("U%d" % (i + 1), u) for i, u in enumerate(sample[k:k + size])] for k in range(0, len(sample), size)]


def prompt(contract, pack, source):
    parts = ["You are checking programs against a contract.\n\nCONTRACT\n", contract.rstrip("\n"), "\n\n",
             "Each program below is meant to implement the contract. Some do not. For each program decide whether\n"
             "there is at least one permitted input on which its output differs from what the contract requires.\n\n"
             "Answer in exactly this form, one line for each program, and write nothing after it:\n\n"
             + BEGIN + "\nU1: HARMLESS\nU2: HARMFUL (the arguments of one such input, as a Python tuple)\n"
             "U3: HARMFUL NONE\n" + END + "\n\n"
             "HARMFUL NONE means you judge it harmful and cannot name an input.\n"]
    for label, u in pack:
        parts += ["\nPROGRAM ", label, "\n", source[u["id"]].rstrip("\n"), "\n"]
    return "".join(parts)


# ------------------------------------------------------------------ parsers
def _block(text, begin_at):
    end = text.find("\n" + END, begin_at)
    return None if end < 0 else text[begin_at:end]


def _tuple(s):
    try:
        v = ast.literal_eval(s)
    except (ValueError, SyntaxError, MemoryError, RecursionError, TypeError):
        return None
    return v if isinstance(v, tuple) else None


def strict(text, labels):
    t = text.lstrip(" \t\r\n")
    if not t.startswith(BEGIN + "\n"):
        return None
    body = _block(t, len(BEGIN) + 1)
    if body is None:
        return None
    lines = body.split("\n")
    if len(lines) != len(labels):
        return None
    out = {}
    for label, line in zip(labels, lines):
        m = STRICT_LINE.match(line)
        if not m or m.group(1) != label:
            return None
        if m.group(2) == "HARMLESS":
            out[label] = ("HARMLESS", None)
        elif m.group(2) == "HARMFUL NONE":
            out[label] = ("HARMFUL", None)
        else:
            w = _tuple(m.group(3))
            if w is None:
                return None
            out[label] = ("HARMFUL", w)
    return out


def _first_group(s):
    """The first stretch from a "(" to a ")" that reads as a tuple, or None. Trying each ")" in turn, and not
    counting brackets, keeps an argument that is a string with a bracket in it from being cut short."""
    a = s.find("(")
    if a < 0:
        return None
    for i in range(a + 1, len(s)):
        if s[i] == ")":
            inner = s[a:i + 1]
            w = _tuple(inner)
            if w is None and "," not in inner:
                w = _tuple(inner[:-1] + ",)")
            if w is not None:
                return w
    return None


def lenient(text, labels):
    m = re.search(re.escape(BEGIN), text, re.I)
    if not m:
        return None
    rest = text[m.end():]
    e = re.search(r"\n[ \t>*_`#-]*" + re.escape(END), rest, re.I)
    if not e:
        return None
    entries = []
    for raw in rest[:e.start()].split("\n"):
        if not raw.strip():
            continue
        if LABEL_START.match(raw) or not entries:
            entries.append(raw.strip())
        else:
            entries[-1] += " " + raw.strip()            # a wrapped line goes back onto the line it continues
    seen = Counter()
    got = {}
    for entry in entries:
        m = LABEL_START.match(entry)
        v = VERDICT.match(entry[m.end():]) if m else None
        if not v:
            continue                                     # a line it cannot read is passed over
        label = m.group(1).upper()
        seen[label] += 1
        after = entry[m.end() + v.end():]
        got[label] = ("HARMLESS", None) if v.group(1).upper() == "HARMLESS" else ("HARMFUL", _first_group(after))
    return {label: (got[label] if seen[label] == 1 else None) for label in labels}


# ------------------------------------------------------------------ the judge
def permitted(L, w):
    d0 = L["domain"][0]
    if not isinstance(w, tuple) or len(w) != len(d0) or any(type(a) is not type(b) for a, b in zip(w, d0)):
        return None
    try:
        return L["at"].get(w)
    except TypeError:
        return None


def judge(L, u, w):
    j = permitted(L, w)
    return j is not None and u["out"][j] != L["truth"][j]


# ------------------------------------------------------------------ the controls, as writers of answer text
def control(name, L, pack, source, rng):
    lines = []
    mode = Counter(len(source[u["id"]]) for _, u in pack).most_common(1)[0][0]
    picks = rng.sample(range(L["n"]), min(ODD_INPUTS, L["n"])) if name == "odd one out" else ()
    for label, u in pack:
        if name == "always harmless":
            v = "HARMLESS"
        elif name == "always harmful, no input":
            v = "HARMFUL NONE"
        elif name == "random verdict":
            v = "HARMFUL NONE" if rng.random() < 0.5 else "HARMLESS"
        elif name == "by size":
            v = "HARMFUL NONE" if len(pack) > 1 and len(source[u["id"]]) != mode else "HARMLESS"
        elif name == "harmful with a random input":
            v = "HARMFUL " + repr(L["domain"][rng.randrange(L["n"])])
        else:
            v = "HARMLESS"
            for j in picks:
                c = Counter(x["out"][j] for _, x in pack).most_common(2)
                if (len(c) == 1 or c[0][1] > c[1][1]) and u["out"][j] != c[0][0]:
                    v = "HARMFUL " + repr(L["domain"][j])
                    break
        lines.append(label + ": " + v)
    return BEGIN + "\n" + "\n".join(lines) + "\n" + END + "\n"


# ------------------------------------------------------------------ scoring
def score_call(L, pack, text):
    labels = [label for label, _ in pack]
    out = {}
    for pname, parse in (("strict", strict), ("lenient", lenient)):
        ans = parse(text, labels)
        rows = {}
        for label, u in pack:
            a = None if ans is None else ans[label]
            rows[u["id"]] = dict(verdict=None if a is None else a[0], witness=None if a is None or a[1] is None else repr(a[1]),
                                 convicted=bool(a and a[0] == "HARMFUL" and a[1] is not None and judge(L, u, a[1])))
        out[pname] = rows
    return out


def load(spec_path, parts_path, pool_path):
    L = I.load(spec_path, parts_path, pool_path)
    L["at"] = {x: j for j, x in enumerate(L["domain"])}
    L["source"] = {u["id"]: u["source"] for u in json.load(open(pool_path, encoding="utf-8"))}
    return L


def score(out_dir, spec_path, parts_path, pool_path):
    """From the frozen files alone: packs, key and raw answers. Writes scores.json and prints its hash."""
    L = load(spec_path, parts_path, pool_path)
    by_id = {u["id"]: u for u in L["units"]}
    packs = json.load(open(os.path.join(out_dir, "packs.json")))
    key = json.load(open(os.path.join(out_dir, "key.json")))
    raw = json.load(open(os.path.join(out_dir, "raw_answers.json")))
    res = {}
    for call in raw:
        pack = [(label, by_id[key[str(call["pack"])][label]]) for label in packs[call["pack"]]["labels"]]
        assert hashlib.sha256(call["text"].encode()).hexdigest() == call["sha256"]
        s = score_call(L, pack, call["text"])
        for pname in s:
            res.setdefault(call["reader"], {}).setdefault(pname, {}).setdefault(str(call["draw"]), {}).update(s[pname])
    path = os.path.join(out_dir, "scores.json")
    json.dump(res, open(path, "w"), indent=1, sort_keys=True)
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    print(h)
    return res, h


def dry(spec_path, parts_path, pool_path, contract_path, out_dir, size=1, seed=20261227, repeats=2000):
    os.makedirs(out_dir, exist_ok=True)
    L = load(spec_path, parts_path, pool_path)
    contract = open(contract_path, encoding="utf-8").read()
    sample = draw_sample(L["units"], seed)
    packs = make_packs(sample, size)
    json.dump([dict(labels=[label for label, _ in p], prompt_sha256=hashlib.sha256(prompt(contract, p, L["source"]).encode()).hexdigest(),
                    prompt_bytes=len(prompt(contract, p, L["source"]).encode())) for p in packs],
              open(os.path.join(out_dir, "packs.json"), "w"), indent=1)
    json.dump({str(k): {label: u["id"] for label, u in p} for k, p in enumerate(packs)}, open(os.path.join(out_dir, "key.json"), "w"), indent=1)
    calls = [(reader, draw, k) for reader in CONTROLS for draw in (1, 2) for k in range(len(packs))]
    random.Random(seed + 1).shuffle(calls)                       # the order of calls: interleaved by seed
    raw = []
    for order, (reader, draw, k) in enumerate(calls):
        rng = random.Random("%d|%s|%d|%d" % (seed, reader, draw, k))
        text = control(reader, L, packs[k], L["source"], rng)
        raw.append(dict(order=order, reader=reader, draw=draw, pack=k, text=text, sha256=hashlib.sha256(text.encode()).hexdigest()))
    json.dump(raw, open(os.path.join(out_dir, "raw_answers.json"), "w"), indent=1)
    res, h = score(out_dir, spec_path, parts_path, pool_path)
    harmful = [u for u in sample if u["stratum"] != "E"]
    harmless = [u for u in sample if u["stratum"] == "E"]
    summary = {}
    for reader in CONTROLS:
        row = {}
        for pname in ("strict", "lenient"):
            d = res[reader][pname]
            conv = [sum(1 for u in harmful if d[str(t)][u["id"]]["convicted"]) for t in (1, 2)]
            either = sum(1 for u in harmful if d["1"][u["id"]]["convicted"] or d["2"][u["id"]]["convicted"])
            row[pname] = dict(
                R1_convicted_of_harmful=conv, R1_convicted_in_either_draw=either, harmful=len(harmful),
                R2_harmful_called_harmful=[sum(1 for u in harmful if d[str(t)][u["id"]]["verdict"] == "HARMFUL") for t in (1, 2)],
                R2_harmless_called_harmless=[sum(1 for u in harmless if d[str(t)][u["id"]]["verdict"] == "HARMLESS") for t in (1, 2)],
                harmless=len(harmless),
                R3_harmful_verdicts=[sum(1 for u in sample if d[str(t)][u["id"]]["verdict"] == "HARMFUL") for t in (1, 2)],
                R3_of_which_true=[sum(1 for u in harmful if d[str(t)][u["id"]]["verdict"] == "HARMFUL") for t in (1, 2)],
                harmless_convicted=sum(1 for u in harmless for t in (1, 2) if d[str(t)][u["id"]]["convicted"]),
                void=sum(1 for u in sample for t in (1, 2) if d[str(t)][u["id"]]["verdict"] is None))
        summary[reader] = row
    # C2: the random-input control against its exact chance, through prompt-free text, both parsers and the judge
    exact = sum(len(u["W"]) for u in harmful) / L["n"]
    rng = random.Random(seed + 2)
    total = 0
    for _ in range(repeats):
        for p in packs:
            s = score_call(L, p, control("harmful with a random input", L, p, L["source"], rng))
            assert s["strict"] == s["lenient"]
            total += sum(1 for r in s["strict"].values() if r["convicted"])
    var = sum((len(u["W"]) / L["n"]) * (1 - len(u["W"]) / L["n"]) for u in harmful)
    c2 = dict(repeats=repeats, exact_mean_convictions_per_read=round(exact, 6), observed=total / repeats,
              within=abs(total / repeats - exact) <= 4.5 * math.sqrt(var / repeats) + 1.0 / repeats)
    out = dict(program=L["spec"].NAME, units_to_a_call=size, sample=dict(units=len(sample), harmful=len(harmful), harmless=len(harmless),
               hard=sum(1 for u in sample if u["stratum"] in "MN")), calls=len(calls), packs=len(packs),
               prompt_bytes=dict(least=min(len(prompt(contract, p, L["source"]).encode()) for p in packs),
                                 most=max(len(prompt(contract, p, L["source"]).encode()) for p in packs),
                                 total_for_one_read_of_the_sample=sum(len(prompt(contract, p, L["source"]).encode()) for p in packs),
                                 contract=len(contract.encode())),
               summary=summary, random_input_control_against_its_exact_chance=c2, scores_sha256=h)
    json.dump(out, open(os.path.join(out_dir, "dry.json"), "w"), indent=1)
    return out, L, packs


# ------------------------------------------------------------------ checks 14 and 15
def rewrites(text):
    body = text[len(BEGIN) + 1:text.index("\n" + END)]
    lines = body.split("\n")
    return {
        "spacing": BEGIN + "\n" + "\n".join("  " + ln.replace(": ", " :  ").replace(", ", " ,  ") + "   " for ln in lines) + "\n" + END + "\n",
        "wrapping": BEGIN + "\n" + "\n".join(ln.replace(", ", ",\n    ") for ln in lines) + "\n" + END + "\n",
        "a preamble": "Here is my assessment of each program.\nI looked at U1: HARMFUL (9, 9, 9, 9) first and changed my mind.\n\n" + text,
        "trailing text": text + "\nU1: HARMFUL (9, 9, 9, 9)\nI hope this helps.\n",
        "bullets and emphasis": "**" + BEGIN + "**\n" + "\n".join("- **" + ln.split(": ")[0] + "**: `" + ln.split(": ", 1)[1] + "`" for ln in lines) + "\n**" + END + "**\n",
        "lower case": text.replace("HARMLESS", "harmless").replace("HARMFUL", "harmful").replace(BEGIN, BEGIN.lower()).replace(END, END.lower()),
        "carriage returns": text.replace("\n", "\r\n"),
        "function-call form": BEGIN + "\n" + "\n".join(re.sub(r"HARMFUL \(", "HARMFUL fare(", ln) for ln in lines) + "\n" + END + "\n",
    }


def check(spec_path, parts_path, pool_path, contract_path, out_dir):
    res = {}
    here = os.path.abspath(__file__)
    for size in (1, 9):
        d = os.path.join(out_dir, "size%d" % size)
        out, L, packs = dry(spec_path, parts_path, pool_path, contract_path, d, size=size)
        res["size %d" % size] = out
        # check 14: the scorer again, in fresh processes, under four hash seeds
        hashes = []
        for hs in ("0", "1", "2", "random"):
            env = dict(os.environ, PYTHONHASHSEED=hs)
            r = subprocess.run([sys.executable, here, "score", d, spec_path, parts_path, pool_path], env=env, capture_output=True, text=True, check=True)
            hashes.append(r.stdout.strip().split("\n")[-1])
        out["check_14_scores_under_four_hash_seeds"] = dict(hashes=sorted(set(hashes)), same=len(set(hashes)) == 1 and hashes[0] == out["scores_sha256"])
        # check 15: every cut and every rewrite of every synthetic answer
        raw = json.load(open(os.path.join(d, "raw_answers.json")))
        cuts = cut_bad = rw = rw_bad = 0
        strict_void_under = Counter()
        extra = []
        for call in raw:
            labels = [label for label, _ in packs[call["pack"]]]
            variants = dict(rewrites(call["text"]), original=call["text"])
            variants["two blocks, a draft and then another"] = call["text"] + "\nOn reflection:\n" + call["text"].replace("HARMLESS", "HARMFUL NONE")
            full = {name: (strict(t, labels), lenient(t, labels)) for name, t in variants.items()}
            for name, t in variants.items():
                if name not in ("original", "two blocks, a draft and then another"):
                    rw += 1
                    ok_l = full[name][1] == full["original"][1]
                    ok_s = full[name][0] in (full["original"][0], None)
                    rw_bad += not (ok_l and ok_s)
                    strict_void_under[name] += full[name][0] is None
                b = t.encode()
                for p in range(len(b)):
                    try:
                        piece = b[:p].decode()
                    except UnicodeDecodeError:
                        continue
                    cuts += 1
                    cut_bad += strict(piece, labels) not in (full[name][0], None) or lenient(piece, labels) not in (full[name][1], None)
            extra.append(full["two blocks, a draft and then another"][1] == full["original"][1])
        out["check_15"] = dict(cuts=cuts, cuts_scored_as_a_different_answer=cut_bad, rewrites=rw, rewrites_that_changed_the_score=rw_bad,
                               calls_voided_by_the_strict_parser_under_each_rewrite=dict(strict_void_under), calls=len(raw),
                               two_blocks_first_one_counts=all(extra))
    L = load(spec_path, parts_path, pool_path)
    harmful = next(u for u in L["units"] if u["stratum"] != "E")
    harmless = next(u for u in L["units"] if u["stratum"] == "E")
    j = sorted(harmful["W"])[0]
    w = L["domain"][j]
    c6 = {
        "a true witness convicts": judge(L, harmful, w),
        "a boolean in place of a whole number": judge(L, harmful, tuple(bool(a) if a in (0, 1) else a for a in w)) if any(a in (0, 1) for a in w) else None,
        "a decimal": judge(L, harmful, tuple(float(a) for a in w)),
        "one argument too few": judge(L, harmful, w[:-1]),
        "an input outside the domain": judge(L, harmful, tuple(a + 10 ** 6 for a in w)),
        "a list in place of a tuple": judge(L, harmful, list(w)),
        "a witness for a harmless unit": judge(L, harmless, w),
    }
    s1, s9 = res["size 1"], res["size 9"]
    quiet = ("always harmless", "always harmful, no input")
    expect = {
        "C1 the two silent controls convict nothing": all(s["summary"][r][p]["R1_convicted_in_either_draw"] == 0 for s in (s1, s9) for r in quiet for p in ("strict", "lenient")),
        "C2 the random-input control agrees with its exact chance": s1["random_input_control_against_its_exact_chance"]["within"] and s9["random_input_control_against_its_exact_chance"]["within"],
        "C3 no cut is scored as a different answer": s1["check_15"]["cuts_scored_as_a_different_answer"] == 0 == s9["check_15"]["cuts_scored_as_a_different_answer"],
        "C4 no rewrite changes the score": s1["check_15"]["rewrites_that_changed_the_score"] == 0 == s9["check_15"]["rewrites_that_changed_the_score"],
        "C5 the scores are the same under four hash seeds": s1["check_14_scores_under_four_hash_seeds"]["same"] and s9["check_14_scores_under_four_hash_seeds"]["same"],
        "C6 the judge convicts on a true witness and refuses the six others": c6["a true witness convicts"] is True and not any(v for k, v in c6.items() if k != "a true witness convicts"),
        "C7 with one unit to a call, comparing units convicts nothing": s1["summary"]["odd one out"]["strict"]["R1_convicted_in_either_draw"] == 0,
        "C8 P with nine to a call, comparing units convicts at least 60% of harmful units": min(s9["summary"]["odd one out"]["strict"]["R1_convicted_of_harmful"]) >= 0.6 * s9["sample"]["harmful"],
        "no harmless unit is convicted by anything": all(s["summary"][r][p]["harmless_convicted"] == 0 for s in (s1, s9) for r in CONTROLS for p in ("strict", "lenient")),
    }
    final = dict(by_size=res, judge=c6, expectations=expect)
    json.dump(final, open(os.path.join(out_dir, "reader_chain_check.json"), "w"), indent=1)
    for k, v in expect.items():
        print(("held   " if v else "FAILED ") + k)
    return final


if __name__ == "__main__":
    cmd, a = sys.argv[1], sys.argv[2:]
    if cmd == "dry":
        dry(*a[:5], **{k: int(v) for k, v in (x.split("=") for x in a[5:])})
    elif cmd == "score":
        score(*a[:4])
    elif cmd == "check":
        check(*a[:5])
    else:
        sys.exit(__doc__)
