# refactor-demo

The same small program before and after a refactor, with written notes on
every change and a test suite that proves the refactor preserved behavior.

The program generates an HTML sales report (totals, per-region revenue,
top product) from a list of sales records.

## What is here

| File | Purpose |
|---|---|
| `sales_report_before.py` | Pre-refactor: one long function, duplicated loops, magic numbers, string concatenation |
| `sales_report_after.py` | Post-refactor: small single-purpose functions, shared aggregation helper, named constants |
| `REFACTORING.md` | What changed and why; the two deliberate degenerate-input fixes; what was deliberately not changed |
| `test_equivalence.py` | Proves byte-identical output on non-empty inputs (return value and stdout) |

## Why

Refactoring judgment is a distinct skill from writing code: the point is to
improve structure **without** changing behavior, and to be able to prove
that claim. This repo demonstrates the loop — refactor, then verify
equivalence with tests rather than assertion.

## How to run

```
python sales_report_before.py    # prints the report (before version)
python sales_report_after.py     # prints the identical report (after version)
python -m unittest test_equivalence -v   # 7 tests, all passing
```

Read `REFACTORING.md` for the change-by-change rationale. The short version:
one 45-line function became six single-purpose functions, the duplicated
region/product loops became one `aggregate()` helper, magic numbers became
named constants, and the only output differences are two degenerate-input
fixes (empty input no longer prints `None ($-1)`).

## Notes

- Standard library only. Python 3.9+.
- The equivalence tests compare both the returned string and captured
  stdout, including line endings.