"""Calculate the expected values for the report tests in Objective 8.

This script only reads the raw CSV files and applies the approved fixes.
It prints one row per test case, in the same order as powerbi/dax/report_tests.dax.

Print the expected values:
    python scripts/report_test_reference.py
Compare them with result 1, copied from DAX query view into a text file:
    python scripts/report_test_reference.py results.txt
"""

import sys
from collections import Counter
from decimal import Decimal

# Do not create a cache folder when the next file is imported.
sys.dont_write_bytecode = True

import measure_reference as ref

RATIO_LIMIT = Decimal("0.0000005")
AVERAGE_LIMIT = Decimal("0.00005")

COLUMNS = [
    "Net Sales",
    "Gross Profit",
    "Profit Margin %",
    "Total Bills",
    "Average Bill Value",
    "Discount %",
    "Units Sold",
    "Net Sales LY",
    "YoY Growth %",
    "Sales Target",
    "Target Gap",
    "Target Achievement %",
    "Store Months Met",
    "Store Months Close",
    "Store Months Missed",
]

# Case number, sort, name, year, months and filters. An empty month list means all months.
CASES = [
    (1, 0, "2025", 2025, [], {}),
    (2, 0, "2024", 2024, [], {}),
    (3, 0, "2025, Oct", 2025, [10], {}),
    (4, 0, "2025, Oct and Nov", 2025, [10, 11], {}),
    (5, 0, "2025, South", 2025, [], {"region": "South"}),
    (6, 0, "2025, May, East", 2025, [5], {"region": "East"}),
    (7, 0, "2025, Express", 2025, [], {"store_type": "Express"}),
    (8, 0, "2025, North, Flagship", 2025, [], {"region": "North", "store_type": "Flagship"}),
    (9, 0, "2025, Electronics", 2025, [], {"category": "Electronics"}),
    (10, 0, "2024, Feb, East, Sports & Fitness", 2024, [2], {"region": "East", "category": "Sports & Fitness"}),
    (11, 0, "2025, click on Mumbai Palm Avenue", 2025, [], {"store_name": "Mumbai Palm Avenue"}),
    (12, 0, "2025, drill down to Bengaluru", 2025, [], {"region": "South", "state": "Karnataka", "city": "Bengaluru"}),
    (14, 0, "2025, Jun, West", 2025, [6], {"region": "West"}),
    (15, 0, "2024, Pune Banyan Square", 2024, [], {"store_name": "Pune Banyan Square"}),
]
for number in range(1, 13):
    CASES.append(
        (15, number, f"2024, Pune Banyan Square, month {number}", 2024, [number], {"store_name": "Pune Banyan Square"})
    )
CASES.sort(key=lambda case: case[:2])

STORE_OF = {row["store_id"]: row for row in ref.STORES}


def chosen_days(year, months):
    """Return the days of the year that are in the chosen months."""
    return [day for day in ref.YEAR_DAYS[year] if not months or day.month in months]


def chosen_stores(filters):
    """Return the store IDs that pass every store filter."""
    result = set()
    for store_id, store in STORE_OF.items():
        if all(store[name] == value for name, value in filters.items() if name != "category"):
            result.add(store_id)
    return result


def chosen_rows(days, stores, category):
    """Return the sales rows of these days, stores and category."""
    rows = []
    for day in days:
        for row in ref.SALES_BY_DAY[day]:
            if row["store_id"] in stores and category in (None, row["category"]):
                rows.append(row)
    return rows


def net_sales(rows):
    """Add up net sales. Return None, a blank, if there are no rows."""
    if not rows:
        return None
    return sum(ref.raw.net_sales(row) for row in rows)


def add_targets(result, rows, days, stores):
    """Add the target values. All cases use complete months."""
    months = {day.replace(day=1) for day in days}
    targets = {}
    for row in ref.TARGETS:
        if row["store_id"] in stores and row["target_month"] in months:
            targets[row["store_id"], row["target_month"]] = row["sales_target"]
    sales = Counter()
    for row in rows:
        sales[row["store_id"], row["sale_date"].replace(day=1)] += ref.raw.net_sales(row)
    status = Counter(ref.status_of(sales[key], target) for key, target in targets.items())
    total = sum(targets.values())
    result["Sales Target"] = total
    result["Target Gap"] = result["Net Sales"] - total
    result["Target Achievement %"] = ref.divide(result["Net Sales"], total)
    for name in ("Met", "Close", "Missed"):
        # A count of zero rows is a blank in DAX.
        result[f"Store Months {name}"] = status[name] or None


def calculate(year, months, filters):
    """Calculate every card value for one case."""
    days = chosen_days(year, months)
    stores = chosen_stores(filters)
    category = filters.get("category")
    rows = chosen_rows(days, stores, category)
    gross = sum(row["quantity"] * row["unit_price"] for row in rows)
    cost = sum(row["quantity"] * row["unit_cost"] for row in rows)
    discount = sum(row["discount_amount"] for row in rows)
    result = dict.fromkeys(COLUMNS)
    net = net_sales(rows)
    result["Net Sales"] = net
    result["Gross Profit"] = net - cost
    result["Profit Margin %"] = ref.divide(net - cost, net)
    result["Total Bills"] = len({row["bill_id"] for row in rows})
    result["Average Bill Value"] = ref.divide(net, result["Total Bills"])
    result["Discount %"] = ref.divide(discount, gross)
    result["Units Sold"] = sum(row["quantity"] for row in rows)
    previous = net_sales(chosen_rows(ref.last_year(days), stores, category))
    if previous is not None:
        result["Net Sales LY"] = previous
        result["YoY Growth %"] = ref.divide(net - previous, previous)
    if category is None:
        # Targets do not exist for a category.
        add_targets(result, rows, days, stores)
    return result


def smallest_selection():
    """Find the smallest possible slicer selection on page 4, to look for empty pages."""
    bills = {}
    for row in ref.SALES:
        day = row["sale_date"]
        key = (day.year, day.month, STORE_OF[row["store_id"]]["region"], row["category"])
        bills.setdefault(key, set()).add(row["bill_id"])
    regions = {store["region"] for store in ref.STORES}
    possible = 24 * len(regions) * len(set(ref.CATEGORY.values()))
    smallest = min(bills, key=lambda key: (len(bills[key]), key))
    print(f"Year, month, region and category: {len(bills)} of {possible} combinations have sales")
    print(f"Smallest: {smallest} with {len(bills[smallest])} bills")


def read_results(file_name):
    """Read the table that was copied from DAX query view."""
    with open(file_name, encoding="utf-8-sig") as file:
        lines = [line.rstrip("\r\n") for line in file]
    start = next(number for number, line in enumerate(lines) if line.startswith("[Case]"))
    header = [name.strip("[]") for name in lines[start].split("\t")]
    results = {}
    for line in lines[start + 1:]:
        cells = line.split("\t")
        if len(cells) < 4 or not cells[0].isdigit():
            break
        cells += [""] * (len(header) - len(cells))
        values = dict(zip(header, cells, strict=False))
        results[int(values["Case"]), int(values["Sort"])] = values
    return results


def is_equal(column, expected, text):
    """Compare one value: money and counts exactly, ratios to 6 decimals, averages to 4."""
    if expected is None or text == "":
        return expected is None and text == ""
    actual = Decimal(text)
    if column.endswith("%"):
        return abs(actual - expected) < RATIO_LIMIT
    if column.startswith("Average"):
        return abs(actual - expected) <= AVERAGE_LIMIT
    return actual == Decimal(expected)


def compare(expected, file_name):
    """Compare all cases with the results from Power BI."""
    results = read_results(file_name)
    if set(results) != set(expected):
        raise SystemExit("FAIL  The cases in the file are not the same.")
    differences = 0
    for key, values in expected.items():
        for column in COLUMNS:
            text = results[key][column].strip()
            if not is_equal(column, values[column], text):
                differences += 1
                print(f"DIFFERENT  case {key}, {column}: expected {values[column]}, found {text}")
    total = len(expected) * len(COLUMNS)
    print(f"Compared {total} values in {len(expected)} rows. Differences: {differences}")
    if differences:
        raise SystemExit("FAIL  Some values are different.")
    print("PASS  All values are equal.")


def main():
    """Print the expected values, or compare them with a file."""
    expected = {}
    for case, sort, _, year, months, filters in CASES:
        expected[case, sort] = calculate(year, months, filters)
    if len(sys.argv) > 1:
        compare(expected, sys.argv[1])
        return
    print("\t".join(["Case", "Sort", "Name"] + COLUMNS))
    for case, sort, name, *_ in CASES:
        values = expected[case, sort]
        cells = [str(case), str(sort), name]
        for column in COLUMNS:
            cells.append(ref.show_value(values[column]))
        print("\t".join(cells))
    print()
    smallest_selection()


if __name__ == "__main__":
    main()
