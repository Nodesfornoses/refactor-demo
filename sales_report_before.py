"""Sales report generator — the BEFORE version (pre-refactor).

One long function: aggregation, formatting, and printing are tangled
together; two near-identical loops; magic numbers; string concatenation
for HTML. See REFACTORING.md for what changed and why.

Output is byte-identical to sales_report_after.py for every non-empty
input (verified by test_equivalence.py), including line endings.
"""


def generate_report(sales):
    """Print an HTML sales report and return it as a string.

    ``sales`` is a list of dicts with keys "region", "product", "units",
    "unit_price".
    """
    html = "<html><body>\n"
    html += "<h1>Sales Report</h1>\n"

    total_units = 0
    total_revenue = 0.0
    for s in sales:
        total_units = total_units + s["units"]
        total_revenue = total_revenue + s["units"] * s["unit_price"]

    html += "<p>Total units: " + str(total_units) + "</p>\n"
    html += "<p>Total revenue: $" + str(round(total_revenue, 2)) + "</p>\n"

    # Per-region breakdown (near-duplicate of the product loop below).
    regions = {}
    for s in sales:
        if s["region"] not in regions:
            regions[s["region"]] = 0
        regions[s["region"]] = regions[s["region"]] + s["units"] * s["unit_price"]

    html += "<h2>By region</h2>\n"
    html += "<ul>\n"
    for r in regions:
        html += "<li>" + r + ": $" + str(round(regions[r], 2)) + "</li>\n"
    html += "</ul>\n"

    # Top product (near-duplicate of the region loop above).
    products = {}
    for s in sales:
        if s["product"] not in products:
            products[s["product"]] = 0
        products[s["product"]] = products[s["product"]] + s["units"] * s["unit_price"]

    best = None
    best_val = -1
    for p in products:
        if products[p] > best_val:
            best_val = products[p]
            best = p

    html += "<h2>Top product</h2>\n"
    html += "<p>" + str(best) + " ($" + str(round(best_val, 2)) + ")</p>\n"
    html += "</body></html>\n"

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