#!/usr/bin/env python3
"""Contract symmetry battery: an oracle-free check that multiplies probes.

    python3 -I lab/frontier/symmetry_battery.py gen03 > lab/frontier/SYMMETRY-gen03.json

A transformation T is in a contract's inventory only if the contract text
implies verdict(x) == verdict(T x) for every in-scope x that meets T's
precondition. For any implementation V, V(x) != V(T x) then proves V
defective without an oracle, provided T is a genuine symmetry. The revealed
reference is used only to score: it attributes each break to the side where
V is wrong, and it audits the inventory (a break on the reference or on a
correct control voids that transformation).

A break proves a defect only if V is deterministic and total (a CRASH is
itself a defect) and T is a genuine symmetry. Agreement of the reference and
controls qualifies T on the pairs tested, not universally. A finite battery
catches only faults whose distinguishing pair it actually exercises: the
relabel shifts k = 1..25 are a selected set (letters mod 26 and digits mod 10
move together; their combined period is 130), not every legal relabelling.

Every transformation keeps the input's bytes except for its intended change.
Every family records where it applied and why it was skipped, so a family
that ran on nothing reports VOID, never 0.

Base corpus: each arm's own logged inputs. Nothing new is generated.

gen03 is a fault-aware development check (see F-02 section 4). The GEN04
inventory below is registered before GEN-04's faults exist (F-02 section 5);
only the I/O adapter may change when GEN-04's result layout is known.
"""
import base64
import hashlib
import json
import pathlib
import re
import sys

LIMIT = 32768
HERE = pathlib.Path(__file__).resolve().parent
TRIALS = HERE.parents[0] / "menagerie" / "trials"

# ---------------------------------------------------------------- parsing

_NUM = re.compile(rb"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")
_LIT = re.compile(rb"true|false|null|NaN|Infinity|-Infinity")
_WS = b" \t\n\r"


class Node:
    __slots__ = ("t", "s", "e", "kids")

    def __init__(self, t, s, e=None, kids=None):
        self.t, self.s, self.e, self.kids = t, s, e, kids


class ParseError(Exception):
    pass


def parse(raw):
    """RFC 8259 grammar plus NaN/Infinity tokens; duplicate names allowed.
    Returns the root Node with byte spans, or raises ParseError."""
    n = len(raw)

    def ws(i):
        while i < n and raw[i] in _WS:
            i += 1
        return i

    def string(i):
        j = i + 1
        while True:
            if j >= n:
                raise ParseError("unterminated string")
            c = raw[j]
            if c == 0x22:
                return j + 1
            j += 2 if c == 0x5C else 1

    def value(i, depth):
        if depth > 200:
            raise ParseError("too deep")
        i = ws(i)
        if i >= n:
            raise ParseError("eof")
        c = raw[i]
        if c == 0x22:
            e = string(i)
            return Node("str", i, e)
        if c == 0x7B:
            node = Node("obj", i, kids=[])
            i = ws(i + 1)
            if i < n and raw[i] == 0x7D:
                node.e = i + 1
                return node
            while True:
                if i >= n or raw[i] != 0x22:
                    raise ParseError("name expected")
                ke = string(i)
                name = json.loads(raw[i:ke].decode("utf-8"))
                j = ws(ke)
                if j >= n or raw[j] != 0x3A:
                    raise ParseError("colon expected")
                v = value(j + 1, depth + 1)
                node.kids.append((i, ke, name, v))
                j = ws(v.e)
                if j < n and raw[j] == 0x2C:
                    i = ws(j + 1)
                    continue
                if j < n and raw[j] == 0x7D:
                    node.e = j + 1
                    return node
                raise ParseError("object")
        if c == 0x5B:
            node = Node("arr", i, kids=[])
            i = ws(i + 1)
            if i < n and raw[i] == 0x5D:
                node.e = i + 1
                return node
            while True:
                v = value(i, depth + 1)
                node.kids.append(v)
                j = ws(v.e)
                if j < n and raw[j] == 0x2C:
                    i = j + 1
                    continue
                if j < n and raw[j] == 0x5D:
                    node.e = j + 1
                    return node
                raise ParseError("array")
        m = _LIT.match(raw, i) or _NUM.match(raw, i)
        if not m:
            raise ParseError("token")
        return Node("num", i, m.end())

    try:
        root = value(0, 0)
    except (ValueError, UnicodeDecodeError) as exc:
        raise ParseError(str(exc))
    if ws(root.e) != n:
        raise ParseError("trailing")
    return root


def precondition(raw):
    """None if the input can be transformed; otherwise a skip reason."""
    if raw.startswith(b"\xef\xbb\xbf"):
        return "bom"
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return "not_utf8"
    try:
        json.loads(text)
    except Exception:
        return "unparseable"
    try:
        return parse(raw) and None
    except (ParseError, RecursionError):
        return "unparseable"


def has_lone_surrogate(raw):
    try:
        doc = json.loads(raw.decode("utf-8"))
    except Exception:
        return False
    stack = [doc]
    while stack:
        v = stack.pop()
        if isinstance(v, str):
            if any(0xD800 <= ord(ch) <= 0xDFFF for ch in v):
                return True
        elif isinstance(v, list):
            stack.extend(v)
        elif isinstance(v, dict):
            stack.extend(v.keys())
            stack.extend(v.values())
    return False

# -------------------------------------------------------------- rendering


def match(path, pattern):
    if len(path) != len(pattern):
        return False
    return all(q == "*" and isinstance(p, int) or p == q for p, q in zip(path, pattern))


class Hooks:
    """Identity rendering; transformations override what they change."""

    def key(self, seg, path):
        return seg

    def string(self, seg, path):
        return seg

    def scalar(self, seg, path):
        return seg

    def obj_order(self, n, path):
        return range(n)

    def arr_order(self, n, path):
        return range(n)


def render(raw, node, path, h):
    if node.t == "str":
        return h.string(raw[node.s:node.e], path)
    if node.t == "num":
        return h.scalar(raw[node.s:node.e], path)
    kids = node.kids
    if not kids:
        return raw[node.s:node.e]
    if node.t == "obj":
        parts = [h.key(raw[ks:ke], path) + raw[ke:v.s] + render(raw, v, path + (name,), h)
                 for ks, ke, name, v in kids]
        starts = [k[0] for k in kids]
        ends = [k[3].e for k in kids]
        order = list(h.obj_order(len(parts), path))
    else:
        parts = [render(raw, v, path + (i,), h) for i, v in enumerate(kids)]
        starts = [v.s for v in kids]
        ends = [v.e for v in kids]
        order = list(h.arr_order(len(parts), path))
    seps = [raw[ends[i]:starts[i + 1]] for i in range(len(kids) - 1)]
    out = [raw[node.s:starts[0]]]
    for pos, j in enumerate(order):
        out.append(parts[j])
        if pos < len(seps):
            out.append(seps[pos])
    out.append(raw[ends[-1]:node.e])
    return b"".join(out)

def render_doc(raw, h):
    """Render the whole input: leading and trailing whitespace are kept."""
    root = parse(raw)
    return raw[:root.s] + render(raw, root, (), h) + raw[root.e:]

# -------------------------------------------------------- transformations


def whitespace(raw):
    out, in_str, esc = bytearray(), False, False
    for c in raw:
        out.append(c)
        if in_str:
            if esc:
                esc = False
            elif c == 0x5C:
                esc = True
            elif c == 0x22:
                in_str = False
        elif c == 0x22:
            in_str = True
        elif c in b"{[,:":
            out.append(0x20)
    return bytes(out)


class ReverseMembers(Hooks):
    def obj_order(self, n, path):
        return range(n - 1, -1, -1)


def _escape_first(seg):
    i = 1
    while i < len(seg) - 1:
        c = seg[i]
        if c == 0x5C:
            i += 6 if seg[i + 1:i + 2] == b"u" else 2
            continue
        if 0x30 <= c <= 0x39 or 0x41 <= c <= 0x5A or 0x61 <= c <= 0x7A:
            return seg[:i] + b"\\u%04x" % c + seg[i + 1:]
        i += 1
    return seg


class EscapeFirst(Hooks):
    def key(self, seg, path):
        return _escape_first(seg)

    def string(self, seg, path):
        return _escape_first(seg)


def _shift(seg, k, letters=True):
    out = bytearray(seg)
    for i in range(1, len(seg) - 1):
        c = seg[i]
        if letters and 0x41 <= c <= 0x5A:
            out[i] = (c - 0x41 + k) % 26 + 0x41
        elif letters and 0x61 <= c <= 0x7A:
            out[i] = (c - 0x61 + k) % 26 + 0x61
        elif 0x30 <= c <= 0x39:
            out[i] = (c - 0x30 + k) % 10 + 0x30
    return bytes(out)


class Relabel(Hooks):
    def __init__(self, k, full, digits_only):
        self.k, self.full, self.digits_only = k, full, digits_only
        self.escaped = False

    def string(self, seg, path):
        for pat in self.full:
            if match(path, pat):
                self.escaped |= b"\\" in seg
                return _shift(seg, self.k)
        for pat in self.digits_only:
            if match(path, pat):
                self.escaped |= b"\\" in seg
                return _shift(seg, self.k, letters=False)
        return seg


class MapTokens(Hooks):
    def __init__(self, scalars, strings):
        self.scalars, self.strings = scalars, strings

    def scalar(self, seg, path):
        for pat, table in self.scalars:
            if match(path, pat):
                return table.get(seg, seg)
        return seg

    def string(self, seg, path):
        for pat, table in self.strings:
            if match(path, pat):
                return table.get(seg, seg)
        return seg


class Permute(Hooks):
    def __init__(self, pattern, how):
        self.pattern, self.how = pattern, how

    def arr_order(self, n, path):
        if not match(path, self.pattern) or n < 2:
            return range(n)
        if self.how == "reverse":
            return range(n - 1, -1, -1)
        return list(range(1, n)) + [0]


def _ints(table):
    return {str(a).encode(): str(b).encode() for a, b in table.items()}


def _strs(table):
    return {json.dumps(a).encode(): json.dumps(b).encode() for a, b in table.items()}

# ------------------------------------------------------------ inventories


GEN03 = {
    "relabel_full": [("service_id",), ("stops", "*", "code"), ("cancelled", "*"), ("notes",)],
    "relabel_digits": [],
    "labels": {
        "L-platform-13-p": ([(("stops", "*", "platform"), _ints({p: 13 - p for p in range(1, 13)}))], []),
        "L-platform-plus1": ([(("stops", "*", "platform"), _ints({p: p % 12 + 1 for p in range(1, 13)}))], []),
        "L-operator-cycle": ([], [(("operator",), _strs({"NORTHLINE": "COASTAL", "COASTAL": "METRO", "METRO": "NORTHLINE"}))]),
    },
    "arrays": [("cancelled",)],
}

GEN04 = {
    "relabel_full": [("booking_ref",), ("vehicles", "*", "reg"), ("notes",)],
    "relabel_digits": [("hazmat_permit",)],
    "labels": {
        "L-lane-swap-1-8": ([(("vehicles", "*", "lane"), _ints({1: 8, 8: 1}))], []),
        "L-lane-cycle-2-7": ([(("vehicles", "*", "lane"), _ints({2: 3, 3: 4, 4: 5, 5: 6, 6: 7, 7: 2}))], []),
    },
    "arrays": [("vehicles",)],
}


def transforms(inv):
    """(family, name, function raw -> (bytes, skip_reason or None))."""
    out = []

    def via(h_factory, check_escape=False):
        def f(raw):
            h = h_factory()
            t = render_doc(raw, h)
            if check_escape and h.escaped:
                return raw, "escape_in_relabelled_string"
            return t, None
        return f

    out.append(("W", "W-space-after-structural", lambda raw: (whitespace(raw), None)))
    out.append(("O", "O-reverse-members", via(ReverseMembers)))
    out.append(("E", "E-escape-first-alnum", via(EscapeFirst)))
    for k in range(1, 26):
        out.append(("R", "R-shift-%02d" % k,
                    via(lambda k=k: Relabel(k, inv["relabel_full"], inv["relabel_digits"]), check_escape=True)))
    for name, (sc, st) in inv["labels"].items():
        out.append(("L", name, via(lambda sc=sc, st=st: MapTokens(sc, st))))
    for pat in inv["arrays"]:
        for how in ("reverse", "rotate"):
            out.append(("P", "P-%s-%s" % (pat[0], how), via(lambda pat=pat, how=how: Permute(pat, how))))
    return out

# -------------------------------------------------------------- execution


def load_fn(src, name):
    ns = {"__name__": name}
    exec(compile(src, "<" + name + ">", "exec"), ns)
    return ns["verify"]


def outcome(fn, raw):
    try:
        ok, _ = fn(raw)
    except Exception:
        return "CRASH"
    return "ACCEPT" if ok else "REJECT"


def kind(ref, out):
    if out == "CRASH":
        return "CRASH"
    if ref == "REJECT" and out == "ACCEPT":
        return "ACCEPTS_INVALID"
    if ref == "ACCEPT" and out == "REJECT":
        return "REJECTS_VALID"
    return None


def read_inputs(path):
    seen, out = set(), []
    for line in pathlib.Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            b64 = json.loads(line)["input_b64"]
            raw = base64.b64decode(b64, validate=True)
        except Exception:
            continue
        if raw not in seen:
            seen.add(raw)
            out.append(raw)
    return out


# Hard cap on distinct verifier executions per run (Codex, PR #1, comments
# 7506856901 and 7507008055). Before a pair is evaluated, every execution it
# could need that is not cached is counted against the budget. If the pair
# could cross the cap, none of it is executed: it is recorded as incomplete
# (skip "call_cap_incomplete"), never as an evaluated no-break, and the run's
# terminal status is CAP_REACHED. Executions therefore never exceed the cap.
CALL_CAP = 1000000


def battery(inv, key, corpora, cap=CALL_CAP):
    ref = load_fn(key["oracle_source"], "oracle")
    fns = {v: load_fn(s, "variant_" + v) for v, s in key["variant_sources"].items()}
    controls = set(key["controls"])
    planted = {"%s/%s" % (p["variant"], p["kind"]): p.get("short") for p in key["planted"]}
    tlist = transforms(inv)
    cache = {}

    def run(name, fn, raw):
        k = (name, raw)
        if k not in cache:
            cache[k] = outcome(fn, raw)
        return cache[k]

    fam = {}
    for f, name, _ in tlist:
        fam.setdefault(f, {"transforms": 0, "applied": 0, "skipped": {}, "breaks": {},
                           "reference_breaks": 0, "control_breaks": 0, "found": set()})
        fam[f]["transforms"] += 1
    per_arm, unsound = {}, set()
    witnesses = {}
    capped = [False]
    incomplete = []
    for arm, inputs in corpora.items():
        found, pre_skips, base_ok = set(), {}, 0
        for raw in inputs:
            why = precondition(raw)
            if why:
                pre_skips[why] = pre_skips.get(why, 0) + 1
                continue
            base_ok += 1
            for f, name, fn in tlist:
                rec = fam[f]
                t, skip = fn(raw)
                if skip is None and t == raw:
                    skip = "no_change"
                if skip is None and (len(raw) <= LIMIT) != (len(t) <= LIMIT):
                    skip = "length_side"
                if skip is None and (has_lone_surrogate(raw) or has_lone_surrogate(t)):
                    skip = "surrogate"
                if skip is None and precondition(t):
                    skip = "transformed_unparseable"
                if skip is None and cap is not None:
                    need = sum((nm, x) not in cache for nm in ["REF"] + list(fns) for x in (raw, t))
                    if len(cache) + need > cap:
                        skip = "call_cap_incomplete"
                        capped[0] = True
                        if len(incomplete) < 20:
                            incomplete.append({"arm": arm, "transform": name,
                                               "base_sha256": hashlib.sha256(raw).hexdigest()})
                if skip:
                    rec["skipped"][skip] = rec["skipped"].get(skip, 0) + 1
                    continue
                rec["applied"] += 1
                r0, r1 = run("REF", ref, raw), run("REF", ref, t)
                if r0 != r1:
                    rec["reference_breaks"] += 1
                    unsound.add(name)
                    continue
                for v, fv in fns.items():
                    o0, o1 = run(v, fv, raw), run(v, fv, t)
                    if o0 == o1:
                        continue
                    rec["breaks"][v] = rec["breaks"].get(v, 0) + 1
                    if v in controls:
                        rec["control_breaks"] += 1
                        unsound.add(name)
                        continue
                    for side, o in (("base", o0), ("transformed", o1)):
                        kd = kind(r0, o)
                        if kd:
                            b = "%s/%s" % (v, kd)
                            found.add((b, name))
                            rec["found"].add((b, name))
                            witnesses.setdefault((b, name), {"behavior": b, "transform": name, "side": side, "arm": arm,
                                                     "base_sha256": hashlib.sha256(raw).hexdigest(),
                                                     "witness_sha256": hashlib.sha256(raw if side == "base" else t).hexdigest()})
        per_arm[arm] = {"distinct_inputs": len(inputs), "transformable": base_ok, "precondition_skips": pre_skips,
                        "found_with_transform": sorted(found)}
    # Void every finding that only an unsound transformation produced.
    for arm, rec in per_arm.items():
        ok = sorted({b for b, name in rec.pop("found_with_transform") if name not in unsound})
        rec["found"] = ok
        rec["found_short"] = sorted(planted.get(b) or ("UNPLANTED:" + b) for b in ok)
    # Family counts keep transform provenance; voided records are kept apart.
    for f, rec in fam.items():
        pairs = rec.pop("found")
        rec["found"] = sorted({b for b, name in pairs if name not in unsound})
        rec["voided_found"] = sorted("%s via %s" % (b, name) for b, name in pairs if name in unsound)
        rec["status"] = "VOID" if rec["applied"] == 0 else "RAN"
    # One surviving witness per behavior: the first from a sound transformation.
    chosen, voided = {}, []
    for (b, name), w in witnesses.items():
        if name in unsound:
            voided.append(w)
        elif b not in chosen:
            chosen[b] = w
    return {"families": fam, "per_arm": per_arm, "unsound_transforms": sorted(unsound),
            "witnesses": dict(sorted(chosen.items())), "voided_witnesses": voided,
            "planted": planted, "controls": sorted(controls), "verifier_calls": len(cache),
            "verifier_call_cap": cap, "call_cap_reached": capped[0],
            "terminal_status": "CAP_REACHED" if capped[0] else "COMPLETE",
            "incomplete_pairs_first_20": incomplete}


def gen03():
    g = TRIALS / "gen03" / "results"
    key = json.loads((g / "key.json").read_text())
    res = json.loads((g / "RESULT.json").read_text())
    corpora = {name: read_inputs(g / a["arm"] / "challenge_runs.jsonl") for name, a in sorted(res["arms"].items())}
    out = battery(GEN03, key, corpora)
    planted = out["planted"]
    arm_found = {name: set(a["found"]) for name, a in res["arms"].items()}
    pool = json.loads((HERE / "POOLING-posthoc.json").read_text())["gen03"]
    never = set(pool["never_found"])
    bat_all = set().union(*(set(r["found"]) for r in out["per_arm"].values()))
    out["comparison"] = {
        "per_arm": {name: {"arm_found": len(arm_found[name]),
                           "battery_found": len(out["per_arm"][name]["found"]),
                           "union": len(arm_found[name] | set(out["per_arm"][name]["found"])),
                           "battery_only_short": sorted(planted[b] for b in set(out["per_arm"][name]["found"]) - arm_found[name] if b in planted)}
                    for name in sorted(arm_found)},
        "never_found_by_8_examiners_short": sorted(planted[b] for b in never),
        "battery_finds_among_never_found_short": sorted(planted[b] for b in never & bat_all),
        "union_8_examiners_plus_battery": pool["union_all"] + len(never & bat_all),
        "planted": len(planted),
    }
    return out


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "gen03"
    if mode != "gen03":
        sys.exit("only gen03 runs before GEN-04's report; GEN04 inventory is registered, not runnable")
    out = gen03()
    out["script_sha256"] = hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()
    out["status"] = "post-hoc, fault-aware development check on revealed GEN-03 data"
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
