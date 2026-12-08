#!/usr/bin/env python3
"""Conformance tests for the reference implementation.

    python3 -I lab/standards/test_integrity.py
"""
import pathlib
import random
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from integrity import (COMPLETED, INCOMPLETE, INCONCLUSIVE, SKIPPED, VOID,  # noqa: E402
                       Budget, CeilingError, Count, Ledger, require_live, verdict)


class HardCeiling(unittest.TestCase):
    def test_never_exceeded_under_random_workloads(self):
        rng = random.Random(20261208)
        for _ in range(300):
            ceiling = rng.randint(0, 500)
            b = Budget("calls", ceiling)
            for _ in range(rng.randint(1, 80)):
                worst = rng.randint(0, 40)
                r = b.reserve(worst)
                if r is None:
                    continue
                with r:
                    r.consume(rng.randint(0, worst))
                self.assertLessEqual(b.consumed + b.reserved, ceiling)
            self.assertLessEqual(b.consumed, ceiling)

    def test_unit_that_could_cross_is_refused_not_started(self):
        b = Budget("calls", 10)
        self.assertIsNotNone(b.reserve(10))
        self.assertIsNone(b.reserve(1))
        self.assertTrue(b.exhausted)

    def test_unused_reservation_returns(self):
        b = Budget("calls", 10)
        with b.reserve(10) as r:
            r.consume(3)
        self.assertEqual(b.consumed, 3)
        self.assertIsNotNone(b.reserve(7))

    def test_overconsumption_is_an_error_not_a_state(self):
        b = Budget("calls", 10)
        r = b.reserve(2)
        r.consume(2)
        with self.assertRaises(CeilingError):
            r.consume(1)

    def test_ceiling_must_be_fixed_integer(self):
        for bad in (None, -1, 1.5, True):
            with self.assertRaises(ValueError):
                Budget("calls", bad)


class ExplicitIncompleteness(unittest.TestCase):
    def ledger(self):
        return Ledger(skip_reasons={"no_change"}, incomplete_reasons={"ceiling", "timeout", "harness_error"})

    def test_complete_only_without_incomplete_units(self):
        lg = self.ledger()
        lg.record("a", COMPLETED)
        lg.record("b", SKIPPED, "no_change")
        self.assertEqual(lg.status(), "COMPLETE")
        lg.record("c", INCOMPLETE, "timeout")
        self.assertEqual(lg.status(), "INCOMPLETE")
        lg.record("d", INCOMPLETE, "ceiling")
        self.assertEqual(lg.status(), "CEILING_REACHED")
        self.assertEqual(lg.receipt()["incomplete_trace"][0], {"unit": "c", "reason": "timeout"})

    def test_exactly_one_final_state(self):
        lg = self.ledger()
        lg.record("a", COMPLETED)
        with self.assertRaises(ValueError):
            lg.record("a", INCOMPLETE, "timeout")

    def test_reasons_come_from_declared_vocabulary(self):
        lg = self.ledger()
        with self.assertRaises(ValueError):
            lg.record("a", SKIPPED, "felt_like_it")
        with self.assertRaises(ValueError):
            lg.record("b", INCOMPLETE, None)


class NoSilentZeros(unittest.TestCase):
    def test_zero_completed_is_void_not_zero(self):
        self.assertEqual(Count("probe outcomes", 0, 0, 8).value, VOID)
        self.assertEqual(Count("probe outcomes", 0, 8, 8).value, 0)
        self.assertIn("VOID", str(Count("probe outcomes", 0, 0, 8)))
        self.assertIn("PARTIAL", str(Count("probe outcomes", 1, 4, 8)))

    def test_count_must_name_unit_and_be_consistent(self):
        with self.assertRaises(ValueError):
            Count("", 0, 1, 1)
        with self.assertRaises(ValueError):
            Count("findings", 2, 1, 1)

    def test_verdict_inconclusive_on_void_or_partial(self):
        def decide(c):
            return "PASS" if c.value == 0 else "FAIL"
        self.assertEqual(verdict([Count("false findings", 0, 0, 5)], decide), INCONCLUSIVE)
        self.assertEqual(verdict([Count("false findings", 0, 3, 5)], decide), INCONCLUSIVE)
        self.assertEqual(verdict([Count("false findings", 0, 3, 5)], decide, allow_partial=True), "PASS")
        self.assertEqual(verdict([Count("false findings", 0, 5, 5)], decide), "PASS")

    def test_liveness_requires_nonzero_on_planted_positive(self):
        def dead(inputs):  # skips everything, like a relation that ignores non-JSON input
            return Count("checked inputs", 0, 0, len(inputs))

        def live(inputs):
            return Count("checked inputs", sum(1 for x in inputs if x == "bad"), len(inputs), len(inputs))
        self.assertFalse(require_live(dead, ["bad"]))
        self.assertTrue(require_live(live, ["bad", "good"]))


if __name__ == "__main__":
    unittest.main(verbosity=1)
