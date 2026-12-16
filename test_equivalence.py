"""Equivalence tests: the before and after versions must agree.

Run: python -m unittest test_equivalence -v

The refactor is behavior-preserving: for every non-empty input the two
versions produce byte-identical output (return value and stdout). The
only differences are the two degenerate-input fixes documented in
REFACTORING.md, which the last two tests pin down.
"""
from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout

import sales_report_before as before
import sales_report_after as after


def run_capturing(func, sales):
    """Call func(sales), capturing stdout. Returns (result, stdout)."""
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        result = func(sales)
    return result, buffer.getvalue()


class EquivalenceTests(unittest.TestCase):
    def test_identical_output_on_sample_data(self):
        before_result, before_stdout = run_capturing(before.generate_report, before.SAMPLE_SALES)
        after_result, after_stdout = run_capturing(after.generate_report, after.SAMPLE_SALES)
        self.assertEqual(before_result, after_result)
        self.assertEqual(before_stdout, after_stdout)

    def test_identical_output_on_single_sale(self):
        sales = [{"region": "R", "product": "P", "units": 1, "unit_price": 0.10}]
        self.assertEqual(
            run_capturing(before.generate_report, sales)[0],
            run_capturing(after.generate_report, sales)[0],
        )

    def test_identical_output_on_repeated_keys(self):
        sales = [
            {"region": "R", "product": "P", "units": 1, "unit_price": 1.0},
            {"region": "R", "product": "P", "units": 2, "unit_price": 2.0},
            {"region": "R", "product": "Q", "units": 3, "unit_price": 3.0},
        ]
        self.assertEqual(
            run_capturing(before.generate_report, sales)[0],
            run_capturing(after.generate_report, sales)[0],
        )

    def test_identical_output_on_tied_products(self):
        # Two products with equal revenue: both versions must pick the
        # first one in insertion order.
        sales = [
            {"region": "R", "product": "Alpha", "units": 2, "unit_price": 5.0},
            {"region": "R", "product": "Beta", "units": 2, "unit_price": 5.0},
        ]
        before_result, _ = run_capturing(before.generate_report, sales)
        after_result, _ = run_capturing(after.generate_report, sales)
        self.assertEqual(before_result, after_result)
        self.assertIn("Alpha", after_result)


class DocumentedDifferencesTests(unittest.TestCase):
    """The two degenerate-input fixes, pinned down explicitly."""

    def test_empty_input_before_prints_nonsense(self):
        before_result, _ = run_capturing(before.generate_report, [])
        self.assertIn("None ($-1)", before_result)

    def test_empty_input_after_prints_none(self):
        after_result, _ = run_capturing(after.generate_report, [])
        self.assertIn("<p>None</p>", after_result)
        self.assertNotIn("$-1", after_result)

    def test_after_does_not_crash_on_empty(self):
        try:
            run_capturing(after.generate_report, [])
        except Exception as exc:
            self.fail("after.generate_report([]) raised %r" % exc)


if __name__ == "__main__":
    unittest.main()