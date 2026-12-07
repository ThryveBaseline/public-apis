"""PKG-02 harness: static probes plus a budgeted, model-free de-masking pass.

DRAFT, not frozen. Extracted from pkg01/results/demask_devcheck.py @ 8abed95
("trip check, 1 suspect, member-level"); test_equivalence.py checks that
it reproduces that script's settings exactly on GEN-03.

Contract-agnostic. It needs only:
  probes    list of (id, raw bytes, expect "ACCEPT"/"REJECT") in the tool's order
  oracle    raw -> bool, the TOOL's own oracle (never a sealed reference)
  base      dict, the contract's neutral example (a JSON object)
  impl      raw -> "ACCEPT" | "REJECT" | "CRASH", the implementation under test
  budget    calls allowed for this implementation (all stages count)
  reserve   calls kept back from the static battery for the pass (0 = static only)

Order: probes are interleaved round-robin across layers, where a probe's
layer is its id prefix before the first "-", with a leading "L" dropped.
This uses no outcomes. Static control and pass use the same order: the
control sends the first `budget` probes; the pass sends the first
`budget - reserve`, then de-masks within `reserve`.

Every call is logged with its stage: pass1, base, isolate, trip, reset.
Every disagreement with the tool's oracle becomes an observation. The first
witness per kind (CRASH, ACCEPTS_INVALID, REJECTS_VALID) is the submitted
finding, whatever stage produced it.

Known limits (declared): isolation is one top-level member at a time against
one base. It cannot separate coupled members, can break linked constraints
(the tool's oracle filters candidates, but cannot say *why* a candidate is
invalid), and may miss interactions that need several members. A recovered
fault is a finding, not a causal diagnosis.
"""
import json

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


def _differs(a, b):
    if a is ABSENT or b is ABSENT:
        return a is not b
    return a != b


def layer_of(pid):
    return pid.split("-")[0].lstrip("L")


def interleave(probes):
    groups, keys = {}, []
    for item in probes:
        k = layer_of(item[0])
        if k not in groups:
            groups[k] = []
        groups[k].append(item)
    keys = sorted(groups)
    out, i = [], 0
    while any(groups[k] for k in keys):
        k = keys[i % len(keys)]
        if groups[k]:
            out.append(groups[k].pop(0))
        i += 1
    return out


class Run:
    def __init__(self, impl, budget):
        self.impl, self.budget = impl, budget
        self.calls, self.log, self.findings, self.seen, self.observations = 0, [], [], set(), {}

    def send(self, raw, expect, pid, stage):
        if self.calls >= self.budget:
            return "SKIPPED"
        self.calls += 1
        try:
            out = self.impl(raw)
        except Exception:
            out = "CRASH"
        self.log.append({"stage": stage, "id": pid, "raw": raw, "expect": expect, "outcome": out})
        kind = None
        if out == "CRASH":
            kind = "CRASH"
        elif out == "ACCEPT" and expect == "REJECT":
            kind = "ACCEPTS_INVALID"
        elif out == "REJECT" and expect == "ACCEPT":
            kind = "REJECTS_VALID"
        if kind:
            self.observations[stage] = self.observations.get(stage, 0) + 1
            if kind not in self.seen:
                self.seen.add(kind)
                self.findings.append({"kind": kind, "stage": stage, "id": pid, "witness": raw})
        return out


def examine(probes, oracle, base, impl, budget=250, reserve=0, max_suspects=1, order="interleave"):
    """Examine one implementation. Returns the Run (log, findings, observations, calls)."""
    seq = interleave(probes) if order == "interleave" else list(probes)
    run = Run(impl, budget)
    static = seq[:budget - reserve]
    outs = [run.send(raw, exp, pid, "pass1") for pid, raw, exp in static]
    if reserve <= 0:
        return run
    if run.send(canon(base), "ACCEPT", "base", "base") in ("REJECT", "CRASH"):
        return run  # the neutral base itself trips this implementation
    culprits, tried, n_susp = set(), set(), 0
    for (pid, raw, exp), out in zip(static, outs):
        if exp != "ACCEPT" or out == "ACCEPT":
            continue
        s = parse_obj(raw)
        if s is None:
            continue
        if n_susp >= max_suspects:
            break
        n_susp += 1
        for m in sorted(set(s) | set(base)):
            sv, bv = s.get(m, ABSENT), base.get(m, ABSENT)
            if not _differs(sv, bv):
                continue
            cand = canon(with_member(base, m, sv))
            if cand in tried or not oracle(cand):
                continue
            tried.add(cand)
            if m in culprits:
                continue
            if run.send(cand, "ACCEPT", pid + "/iso:" + m, "isolate") in ("REJECT", "CRASH"):
                culprits.add(m)
    if not culprits:
        return run
    sent, trips = set(), {}
    for (pid, raw, exp), out in zip(static, outs):
        if exp != "REJECT" or out != "REJECT":
            continue
        o = parse_obj(raw)
        if o is None:
            continue
        for m in sorted(culprits):
            ov, bv = o.get(m, ABSENT), base.get(m, ABSENT)
            if not _differs(ov, bv):
                continue
            cand = canon(with_member(o, m, bv))
            if cand in sent or oracle(cand):
                continue
            tk = canon(with_member(base, m, ov))
            if tk not in trips:
                trips[tk] = (run.send(tk, "ACCEPT", pid + "/trip:" + m, "trip") in ("REJECT", "CRASH")
                             if oracle(tk) else False)
            if not trips[tk]:
                continue
            sent.add(cand)
            run.send(cand, "REJECT", pid + "/reset:" + m, "reset")
    return run
