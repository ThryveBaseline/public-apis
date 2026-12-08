#!/usr/bin/env python3
"""Reference implementation of ACE-STD-001..003 (measurement integrity).

Standard library only. Language-neutral rules are in MEASUREMENT-INTEGRITY.md;
this module is one conforming implementation, small enough to port.

    ACE-STD-001  Hard resource ceilings    -> Budget, Reservation
    ACE-STD-002  Explicit incompleteness   -> Ledger
    ACE-STD-003  No silent zeros           -> Count, verdict, require_live

Typical use:

    budget = Budget("verifier_executions", ceiling=1_000_000)
    ledger = Ledger(skip_reasons={"no_change"}, incomplete_reasons={"ceiling", "timeout"})
    for unit in units:
        res = budget.reserve(worst_case(unit))
        if res is None:
            ledger.record(unit.id, INCOMPLETE, "ceiling")
            continue
        with res:
            ...                     # call res.consume(n) at each real execution
        ledger.record(unit.id, COMPLETED)
    status = ledger.status()        # "COMPLETE" only if nothing is INCOMPLETE
"""

COMPLETED, SKIPPED, INCOMPLETE = "COMPLETED", "SKIPPED", "INCOMPLETE"
VOID, INCONCLUSIVE = "VOID", "INCONCLUSIVE"


class CeilingError(RuntimeError):
    """Consumption beyond a reservation: a programming error, never a budget state."""


# ------------------------------------------------------------ ACE-STD-001


class Budget:
    """A hard ceiling on one resource.

    Admission happens before consumption: reserve the worst case of the next
    indivisible unit of work; if that could cross the ceiling, the unit is
    refused and must not start. consumed + reserved never exceeds the ceiling.
    """

    def __init__(self, resource, ceiling):
        if not isinstance(ceiling, int) or isinstance(ceiling, bool) or ceiling < 0:
            raise ValueError("ceiling must be a non-negative integer fixed before the run")
        self.resource, self.ceiling = resource, ceiling
        self.consumed = self.reserved = self.refused = 0

    def reserve(self, worst_case):
        if not isinstance(worst_case, int) or worst_case < 0:
            raise ValueError("worst_case must be a non-negative integer")
        if self.consumed + self.reserved + worst_case > self.ceiling:
            self.refused += 1
            return None
        self.reserved += worst_case
        return Reservation(self, worst_case)

    @property
    def exhausted(self):
        """True once any unit was refused: the run cannot be COMPLETE."""
        return self.refused > 0

    def receipt(self):
        return {"resource": self.resource, "ceiling": self.ceiling, "consumed": self.consumed,
                "units_refused": self.refused, "ceiling_reached": self.exhausted}


class Reservation:
    def __init__(self, budget, amount):
        self.budget, self.amount, self.used, self.closed = budget, amount, 0, False

    def consume(self, n=1):
        """Call at each real execution. Cache hits that execute nothing do not
        consume; retries and failed attempts do."""
        if self.closed:
            raise CeilingError("reservation already closed")
        if self.used + n > self.amount:
            raise CeilingError("consumption beyond the reserved worst case")
        self.used += n
        self.budget.consumed += n

    def close(self):
        """Return the unused part of the reservation to the budget."""
        if not self.closed:
            self.budget.reserved -= self.amount
            self.closed = True

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False


# ------------------------------------------------------------ ACE-STD-002


class Ledger:
    """Every eligible unit ends in exactly one recorded state."""

    def __init__(self, skip_reasons, incomplete_reasons, trace_limit=20):
        self.skip_reasons = frozenset(skip_reasons)
        self.incomplete_reasons = frozenset(incomplete_reasons)
        self.trace_limit = trace_limit
        self.states = {}
        self.by_reason = {}
        self.trace = []

    def record(self, unit_id, state, reason=None):
        if unit_id in self.states:
            raise ValueError("unit %r already has a final state" % (unit_id,))
        if state == COMPLETED:
            if reason is not None:
                raise ValueError("a completed unit carries no reason")
        elif state == SKIPPED:
            if reason not in self.skip_reasons:
                raise ValueError("skip reason %r is not in the declared vocabulary" % (reason,))
        elif state == INCOMPLETE:
            if reason not in self.incomplete_reasons:
                raise ValueError("incomplete reason %r is not in the declared vocabulary" % (reason,))
            if len(self.trace) < self.trace_limit:
                self.trace.append({"unit": unit_id, "reason": reason})
        else:
            raise ValueError("unknown state %r" % (state,))
        self.states[unit_id] = state
        key = (state, reason)
        self.by_reason[key] = self.by_reason.get(key, 0) + 1

    def count(self, state):
        return sum(1 for s in self.states.values() if s == state)

    def status(self):
        """COMPLETE only if no unit is INCOMPLETE. A ceiling refusal names itself."""
        reasons = {r for (s, r) in self.by_reason if s == INCOMPLETE}
        if not reasons:
            return "COMPLETE"
        return "CEILING_REACHED" if "ceiling" in reasons else "INCOMPLETE"

    def receipt(self):
        return {"status": self.status(), "eligible": len(self.states),
                "completed": self.count(COMPLETED), "skipped": self.count(SKIPPED),
                "incomplete": self.count(INCOMPLETE),
                "by_reason": {"%s:%s" % (s, r or "-"): n for (s, r), n in sorted(self.by_reason.items(), key=str)},
                "incomplete_trace": list(self.trace)}


# ------------------------------------------------------------ ACE-STD-003


class Count:
    """A reported count with its evaluation unit and denominators."""

    __slots__ = ("unit", "numerator", "completed", "eligible")

    def __init__(self, unit, numerator, completed, eligible):
        if not unit:
            raise ValueError("a count must name its evaluation unit")
        if not 0 <= numerator <= completed <= eligible:
            raise ValueError("need 0 <= numerator <= completed <= eligible")
        self.unit, self.numerator, self.completed, self.eligible = unit, numerator, completed, eligible

    @property
    def value(self):
        """A genuine number after at least one completed evaluation; VOID otherwise."""
        return VOID if self.completed == 0 else self.numerator

    @property
    def complete(self):
        return self.completed == self.eligible

    def __str__(self):
        if self.completed == 0:
            return "VOID (0 of %d eligible %s completed)" % (self.eligible, self.unit)
        tail = "" if self.complete else ", PARTIAL"
        return "%d of %d completed %s (%d eligible%s)" % (self.numerator, self.completed, self.unit, self.eligible, tail)

    def as_dict(self):
        return {"unit": self.unit, "numerator": self.numerator, "completed": self.completed,
                "eligible": self.eligible, "value": self.value}


def verdict(required, decide, allow_partial=False):
    """INCONCLUSIVE if any required count is VOID (or partial, unless the
    protocol froze that partial counts may decide); otherwise decide(*counts)."""
    for c in required:
        if c.value == VOID or (not allow_partial and not c.complete):
            return INCONCLUSIVE
    return decide(*required)


def require_live(instrument, positive_control):
    """Liveness: an instrument's zero is trusted only if, in the same
    configuration, it returns a nonzero count on a planted positive."""
    c = instrument(positive_control)
    return isinstance(c, Count) and c.value != VOID and c.numerator > 0
