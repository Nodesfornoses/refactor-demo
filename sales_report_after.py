"""Sales report generator — the AFTER version (post-refactor).

Same output as sales_report_before.py for every non-empty input
(verified by test_equivalence.py), with two documented fixes that only
manifest on degenerate input:
  - empty input prints "<p>None</p>" instead of the nonsensical
    "<p>None ($-1)</p>";
  - if every product revenue were negative, the top product is still
    found (the before version's -1 sentinel would miss it).

See REFACTORING.md for the full list of changes and the behavior changes
that were deliberately NOT made (sorted output, Decimal money).
"""
from collections import defaultdict

MONEY_DECIMALS = 2
NO_TOP_PRODUCT = "None"


def line_revenue(sale):
    """Revenue of a single sale line."""
    return sale["units"] * sale["unit_price"]


def aggregate(sales, key):
    """Total revenue per value of ``key``, in first-seen order.

    Replaces the two near-identical accumulation loops in the before
    version. Insertion order is preserved so the output matches the
    before version exactly.
    """
    totals = defaultdict(float)
    for sale in sales:
        totals[sale[key]] += line_revenue(sale)
    return dict(totals)


def money(value):
    """Format a revenue value exactly as the before version did."""
    return "$" + str(round(value, MONEY_DECIMALS))


def top_product(by_product):
    """Name of the highest-revenue product, or None when there are none.

    ``max`` returns the first maximum in iteration order, matching the
    before version's strict ``>`` comparison.
    """
    if not by_product:
        return None
    return max(by_product, key=by_product.get)


def render_report(sales):
    """Build the HTML report string. Does not print."""
    total_units = sum(sale["units"] for sale in sales)
    # Start from 0.0 so the float accumulation matches the before version
    # exactly, including the empty-input rendering ("$0.0", not "$0").
    total_revenue = sum((line_revenue(sale) for sale in sales), 0.0)

    by_region = aggregate(sales, "region")
    by_product = aggregate(sales, "product")

    lines = [
        "<html><body>",
        "<h1>Sales Report</h1>",
        "<p>Total units: %d</p>" % total_units,
        "<p>Total revenue: %s</p>" % money(total_revenue),
        "<h2>By region</h2>",
        "<ul>",
    ]
    for region, revenue in by_region.items():
        lines.append("<li>%s: %s</li>" % (region, money(revenue)))
    lines.append("</ul>")
    lines.append("<h2>Top product</h2>")
    best = top_product(by_product)
    if best is None:
        lines.append("<p>%s</p>" % NO_TOP_PRODUCT)
    else:
        lines.append("<p>%s (%s)</p>" % (best, money(by_product[best])))
    lines.append("</body></html>")
    return "\n".join(lines) + "\n"


def generate_report(sales):
    """Print the HTML sales report and return it as a string.

    Same interface as the before version.
    """
    html = render_report(sales)
    print(html)
    return html


SAMPLE_SALES = [
    {"region": "North", "product": "Widget", "units": 3, "unit_price": 19.99},
    {"region": "South", "product": "Gadget", "units": 2, "unit_price": 4.99},
    {"region": "North", "product": "Gadget", "units": 5, "unit_price": 4.99},
    {"region": "East", "product": "Widget", "units": 1, "unit_price": 19.99},
    {"region": "South", "product": "Doohickey", "units": 4, "unit_price": 2.50},
]


if __name__ == "__main__":
    generate_report(SAMPLE_SALES)