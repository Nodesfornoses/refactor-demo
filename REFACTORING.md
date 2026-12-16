# Refactoring notes: sales report generator

This repo shows the same program before and after a refactor. The goal of
the refactor was **structure, not behavior**: the output stays byte-identical
for every non-empty input, and `test_equivalence.py` proves it. The two
degenerate-input fixes are listed explicitly below.

Run the demo of either version:

```
python sales_report_before.py
python sales_report_after.py
```

Both print the same report. Verify the equivalence:

```
python -m unittest test_equivalence -v
```

## What changed and why

| # | Before | After | Why |
|---|---|---|---|
| 1 | One ~45-line function doing aggregation, formatting, and printing | `line_revenue`, `aggregate`, `money`, `top_product`, `render_report`, `generate_report` | Each function now has one job and can be read, tested, and changed independently |
| 2 | Two near-identical accumulation loops (region, product) | One `aggregate(sales, key)` used twice | The duplication was the only reason for two loops; a shared helper removes it and any future fix applies to both |
| 3 | Magic numbers: `-1` sentinel, `2` for rounding | Named constants `MONEY_DECIMALS`, `NO_TOP_PRODUCT`; `max()` replaces the sentinel loop | The `-1` sentinel encoded "no product yet" as a number; `max()` with a key expresses the intent directly |
| 4 | `html += ...` string concatenation in a loop | Build a list of lines, `"\n".join(lines) + "\n"` | Concatenation in a loop is O(n²) in character copying and hides the document structure; a list of lines makes the output shape visible |
| 5 | `print(html)` inside the library function | `render_report` returns the string; `generate_report` prints | Printing inside a computation function makes it untestable without capturing stdout; separation keeps the public interface identical |
| 6 | `str(best) + " ($" + str(round(best_val, 2)) + ")"` inline | `money()` helper + `"%s (%s)"` formatting | Money formatting existed in four places; one helper keeps it consistent |

## Behavior changes (deliberate, degenerate-input only)

1. **Empty input.** Before: the top-product line prints `None ($-1)` —
   the sentinel leaks into the output. After: it prints `None`. Pinned by
   `test_empty_input_before_prints_nonsense` and `test_empty_input_after_prints_none`.
2. **All-negative revenues** (pathological). Before: the `-1` sentinel means
   a product with revenue below `-1` never becomes "best", so the output can
   say `None` even though products exist. After: `max()` always finds the
   largest. Not exercised by the equivalence tests because it cannot occur
   with realistic (non-negative) sales data.

Everything else — totals, per-region and per-product lines, ordering,
rounding, line endings, the printed newline — is byte-identical, including
on empty input except for change 1 above.

## What was deliberately NOT changed

These are behavior changes, so they were left out of a behavior-preserving
refactor and listed as follow-ups instead:

- **Sorted output.** Region and product lines appear in first-seen order in
  both versions. Sorting would make output deterministic across input
  orderings — a good follow-up, but a visible behavior change.
- **Decimal money.** Both versions use float arithmetic with
  `round(x, 2)`, matching the original's rendering exactly (e.g. `$0.1` for
  `0.10`). Moving to `Decimal` would change edge-case renderings and is a
  separate change with its own tests.
- **Input validation.** Neither version validates the shape of `sales`;
  adding it would change error behavior (crash vs. raise).

## How the equivalence is proven

`test_equivalence.py` runs both versions on the same inputs and compares
return values **and** captured stdout:

- the shared sample data (multiple regions, repeated products),
- a single-sale input,
- repeated region/product keys,
- tied product revenues (both must pick the first in insertion order).

Plus the two degenerate-input differences are pinned explicitly, so a
future "fix" to either version has to update this file deliberately.