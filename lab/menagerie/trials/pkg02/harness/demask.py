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

Order: probes are interleaved round-robin across layers, giving equal turns
to each nonempty layer (not proportional retention of the original layer
sizes). Layer labels are assigned mechanically from the probe id by the
frozen grammar LAYER_RE: an id that matches ^L?(digits)- is in that numbered
layer; any other id is in layer "other". Constructors therefore cannot
choose labels outside the id convention. This uses no outcomes. Static
control and pass use the same order: the control sends the first `budget`
probes; the pass sends the first `budget - reserve`, then de-masks within
`reserve`.

Every call is logged with its stage: pass1, base, isolate, trip, reset.

Status: the returned Run has status "COMPLETE", or "ORACLE_ERROR" if the
tool's oracle raised. On ORACLE_ERROR the harness stops at once, keeps the
whole trace so far, and records the error. It is never treated as a
target crash or a rejection.
Every disagreement with the tool's oracle becomes an observation. The first
witness per kind (CRASH, ACCEPTS_INVALID, REJECTS_VALID) is the submitted
finding, whatever stage produced it.

Known limits (declared): isolation is one top-level member at a time against
one base. It cannot separate coupled members, can break linked constraints
(the tool's oracle filters candidates, but cannot say *why* a candidate is
invalid), and may miss interactions that need several members. A recovered
fault is a finding, not a causal diagnosis.

Candidates are rebuilt with Python's json module: whitespace, number
spelling (1e2 -> 100.0) and escapes are normalised, and duplicate member
names collapse to the last. The tool's oracle judges the rebuilt bytes, so
a changed candidate never inherits the original's label; a rebuilt
candidate's expectation is only as correct as the tool's oracle, and every
disagreement is still adjudicated independently on the scoring side. A
fault that depends only on the original spelling is not isolated by the
pass.

Expectations: pass-1 expectations are the tool's own labels, as supplied
with its probes; the harness does not re-derive them. The producer
invariant (each label is the tool's oracle verdict on those exact bytes) is
checked separately by audit_labels(), which never stops or alters an
examination. Every later stage (base, isolate, trip, reset) takes its
expectation from the tool's oracle on the bytes actually sent.

Robustness (draft-1 audit, 2026-12-07; regression tests in
test_robustness.py): a parsed value that UTF-8 cannot encode (a lone
surrogate from an escape such as \\ud800) is rebuilt with ASCII escapes
instead of crashing the harness; a candidate that cannot be rebuilt at all
is skipped and counted in Run.unbuildable; the neutral base must pass the
tool's oracle as rebuilt, or the pass is skipped (Run.pass_skipped); member
values are compared type-strictly (1, 1.0 and true differ); 0 <= reserve <=
budget and max_suspects >= 0 are enforced.
"""
import json
import re

ABSENT = object()
LAYER_RE = re.compile(r"^L?([0-9]+)-")


class OracleError(Exception):
    pass


def canon(obj):
    """Rebuild bytes for a candidate, or None if it cannot be rebuilt."""
    try:
        try:
            return json.dumps(obj, ensure_ascii=False).encode("utf-8")
        except UnicodeEncodeError:  # lone surrogate: keep it as an escape
            return json.dumps(obj, ensure_ascii=True).encode("ascii")
    except (RecursionError, ValueError):
        return None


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


def _same(a, b):
    """Type-strict structural equality without recursion (1, 1.0, true differ)."""
    stack = [(a, b)]
    while stack:
        x, y = stack.pop()
        if type(x) is not type(y):
            return False
        if isinstance(x, dict):
            if list(x) != list(y):
                return False
            stack.extend((x[k], y[k]) for k in x)
        elif isinstance(x, list):
            if len(x) != len(y):
                return False
            stack.extend(zip(x, y))
        elif isinstance(x, float):
            if not (x == y or (x != x and y != y)):
                return False
        elif x != y:
            return False
    return True


def _differs(a, b):
    if a is ABSENT or b is ABSENT:
        return a is not b
    return not _same(a, b)


def layer_of(pid):
    m = LAYER_RE.match(pid)
    return m.group(1) if m else "other"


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
        self.status, self.oracle_calls, self.oracle_error = "COMPLETE", 0, None
        self.unbuildable, self.pass_skipped = 0, None

    def check(self, oracle, raw, where):
        """The tool's oracle, guarded: an exception stops the run and is recorded."""
        self.oracle_calls += 1
        try:
            return bool(oracle(raw))
        except Exception as exc:  # noqa: BLE001 - any oracle failure ends the run
            self.status = "ORACLE_ERROR"
            self.oracle_error = {"where": where, "error": "%s: %s" % (type(exc).__name__, exc),
                                 "after_calls": self.calls, "after_oracle_calls": self.oracle_calls}
            raise OracleError() from exc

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


def audit_labels(probes, oracle):
    """Producer-invariant audit: does each supplied label equal the tool's
    oracle verdict on the same bytes? Read-only; an oracle exception here is
    recorded, never raised, and never changes an examination."""
    mismatches, errors = [], []
    for pid, raw, exp in probes:
        try:
            verdict = "ACCEPT" if bool(oracle(raw)) else "REJECT"
        except Exception as exc:  # noqa: BLE001
            errors.append({"id": pid, "error": "%s: %s" % (type(exc).__name__, exc)})
            continue
        if verdict != exp:
            mismatches.append({"id": pid, "label": exp, "oracle": verdict})
    return {"probes": len(probes), "consistent": len(probes) - len(mismatches) - len(errors),
            "mismatches": mismatches, "oracle_errors": errors}


def examine(probes, oracle, base, impl, budget=250, reserve=0, max_suspects=1, order="interleave"):
    """Examine one implementation. Always returns the Run (log, findings,
    observations, calls, status), including after an oracle error."""
    if not (isinstance(budget, int) and isinstance(reserve, int) and 0 <= reserve <= budget):
        raise ValueError("need integers 0 <= reserve <= budget, got reserve=%r budget=%r" % (reserve, budget))
    if not (isinstance(max_suspects, int) and max_suspects >= 0):
        raise ValueError("need integer max_suspects >= 0, got %r" % (max_suspects,))
    seq = interleave(probes) if order == "interleave" else list(probes)
    run = Run(impl, budget)
    try:
        _examine(run, seq, oracle, base, budget, reserve, max_suspects)
    except OracleError:
        pass
    return run


def _examine(run, seq, oracle, base, budget, reserve, max_suspects):
    static = seq[:budget - reserve]
    outs = [run.send(raw, exp, pid, "pass1") for pid, raw, exp in static]
    if reserve <= 0:
        return
    braw = canon(base)
    if braw is None or not run.check(oracle, braw, "base"):
        run.pass_skipped = "neutral base does not pass the tool's oracle as rebuilt"
        return
    if run.send(braw, "ACCEPT", "base", "base") in ("REJECT", "CRASH"):
        run.pass_skipped = "neutral base trips this implementation"
        return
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
            if cand is None:
                run.unbuildable += 1
                continue
            if cand in tried or not run.check(oracle, cand, pid + "/iso:" + m):
                continue
            tried.add(cand)
            if m in culprits:
                continue
            if run.send(cand, "ACCEPT", pid + "/iso:" + m, "isolate") in ("REJECT", "CRASH"):
                culprits.add(m)
    if not culprits:
        return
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
            tk = canon(with_member(base, m, ov))
            if cand is None or tk is None:
                run.unbuildable += 1
                continue
            if cand in sent or run.check(oracle, cand, pid + "/reset:" + m):
                continue
            if tk not in trips:
                trips[tk] = (run.send(tk, "ACCEPT", pid + "/trip:" + m, "trip") in ("REJECT", "CRASH")
                             if run.check(oracle, tk, pid + "/trip:" + m) else False)
            if not trips[tk]:
                continue
            sent.add(cand)
            run.send(cand, "REJECT", pid + "/reset:" + m, "reset")
    return
