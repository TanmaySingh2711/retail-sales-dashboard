"""Calculate the expected results of all DAX measures in Objective 6.

This script only reads the raw CSV files and applies the approved fixes.
It prints two tables in the same order as powerbi/dax/measure_checks.dax.
Run from the project folder: python scripts/measure_reference.py
"""

import sys
from collections import defaultdict
from datetime import date
from datetime import timedelta
from decimal import Decimal

# Do not create a cache folder when the next files are imported.
sys.dont_write_bytecode = True

import reference_totals as base
import verify_raw_data as raw

ONE_DAY = timedelta(days=1)

SALES_COLUMNS = [
    "Days",
    "Gross Sales",
    "Total Discount",
    "Net Sales",
    "Total Cost",
    "Gross Profit",
    "Profit Margin %",
    "Discount %",
    "Units Sold",
    "Total Bills",
    "Average Bill Value",
    "Average Daily Sales",
]
TARGET_COLUMNS = [
    "Net Sales",
    "Sales Target",
    "Target Achievement %",
    "Target Gap",
    "Target Status",
    "Store Months Met",
    "Store Months Close",
    "Store Months Missed",
    "Net Sales LY",
    "YoY Growth %",
    "Net Sales YTD",
    "Net Sales YTD LY",
    "YTD Growth %",
]

# Measures of the full period that must equal an approved total in verify_raw_data.py.
APPROVED_SALES = ["Net Sales", "Total Cost", "Gross Profit", "Total Bills", "Units Sold", "Total Discount"]
APPROVED_TARGETS = ["Sales Target", "Store Months Met", "Store Months Close", "Store Months Missed"]


# ---------- Load the data ----------

PRODUCTS, STORES, TARGETS, SALES = base.load_clean_tables()
STORE_NAME = {row["store_id"]: row["store_name"] for row in STORES}
PRODUCT_NAME = {row["product_id"]: row["product_name"] for row in PRODUCTS}
CATEGORY = {row["product_id"]: row["category"] for row in PRODUCTS}
SALES_BY_DAY = defaultdict(list)
# The same rows for each filter value, so that a filter does not read every row again.
SALES_BY_FILTER = defaultdict(list)
for sale in SALES:
    sale["store"] = STORE_NAME[sale["store_id"]]
    sale["product"] = PRODUCT_NAME[sale["product_id"]]
    sale["category"] = CATEGORY[sale["product_id"]]
    sale["level"] = base.LEVELS[base.discount_order(sale)]
    SALES_BY_DAY[sale["sale_date"]].append(sale)
    for name in ("store", "product", "category", "level"):
        SALES_BY_FILTER[name, sale[name], sale["sale_date"]].append(sale)


# ---------- Dates ----------

def days_between(first, last):
    """List every day from the first to the last date."""
    count = (last - first).days + 1
    return [first + timedelta(days=number) for number in range(count)]


def month_end(day):
    """Return the last day of the month."""
    next_month = (day.replace(day=1) + timedelta(days=32)).replace(day=1)
    return next_month - ONE_DAY


ALL_DAYS = days_between(base.START_DATE, base.END_DATE)
YEAR_DAYS = {year: [day for day in ALL_DAYS if day.year == year] for year in (2024, 2025)}


def last_year(days):
    """Return the same days one year earlier.

    If the last two days of February 2025 are both selected, the period runs
    to the end of the month, so 29 February 2024 is included.
    """
    if days[0].year == base.START_DATE.year:
        return []
    result = {day.replace(year=day.year - 1) for day in days}
    if {date(2025, 2, 27), date(2025, 2, 28)} <= set(days):
        result.add(date(2024, 2, 29))
    return sorted(result)


# ---------- Measures ----------

def divide(top, bottom):
    """Divide two numbers. Return None, a blank, if one of them is missing."""
    if top is None or not bottom:
        return None
    return Decimal(top) / Decimal(bottom)


def get_sales(days, filters):
    """Return the sales rows of these days that pass every filter."""
    if not filters:
        return [row for day in days for row in SALES_BY_DAY.get(day, [])]
    (column, value), *others = filters.items()
    return [
        row
        for day in days
        for row in SALES_BY_FILTER.get((column, value, day), [])
        if all(row[name] == other for name, other in others)
    ]


def net_of(days, filters):
    """Return net sales, or None if there are no rows."""
    rows = get_sales(days, filters)
    if not rows:
        return None
    return sum(raw.net_sales(row) for row in rows)


def sales_measures(days, filters):
    """Calculate the base and ratio measures for one selection."""
    rows = get_sales(days, filters)
    gross = sum(row["quantity"] * row["unit_price"] for row in rows)
    discount = sum(row["discount_amount"] for row in rows)
    cost = sum(row["quantity"] * row["unit_cost"] for row in rows)
    bills = len({row["bill_id"] for row in rows})
    net = gross - discount
    return {
        "Days": len(days),
        "Gross Sales": gross,
        "Total Discount": discount,
        "Net Sales": net,
        "Total Cost": cost,
        "Gross Profit": net - cost,
        "Profit Margin %": divide(net - cost, net),
        "Discount %": divide(discount, gross),
        "Units Sold": sum(row["quantity"] for row in rows),
        "Total Bills": bills,
        "Average Bill Value": divide(net, bills),
        "Average Daily Sales": divide(net, len(days)),
    }


def status_of(net, target):
    """Return Met, Close or Missed from exact values."""
    if net >= target:
        return "Met"
    if net >= target * Decimal("0.9"):
        return "Close"
    return "Missed"


def target_measures(days, filters):
    """Calculate the target and time measures for one selection."""
    result = dict.fromkeys(TARGET_COLUMNS)
    net = net_of(days, filters)
    result["Net Sales"] = net

    # Targets need complete months, and no filter except the store.
    months = {day.replace(day=1) for day in days}
    days_needed = sum(month_end(month).day for month in months)
    if len(days) == days_needed and set(filters) <= {"store"}:
        store = filters.get("store")
        rows = [
            row
            for row in TARGETS
            if row["target_month"] in months
            and store in (None, STORE_NAME[row["store_id"]])
        ]
        target = sum(row["sales_target"] for row in rows)
        result["Sales Target"] = target
        result["Target Achievement %"] = divide(net, target)
        result["Target Gap"] = net - target
        result["Target Status"] = status_of(net, target)
        counts = defaultdict(int)
        for row in rows:
            month = row["target_month"]
            month_days = days_between(month, month_end(month))
            month_net = net_of(month_days, {"store": STORE_NAME[row["store_id"]]})
            counts[status_of(month_net, row["sales_target"])] += 1
        for name in ("Met", "Close", "Missed"):
            # A count of zero rows is a blank in DAX.
            result[f"Store Months {name}"] = counts[name] or None

    # Time measures need a selection inside one year.
    if len({day.year for day in days}) == 1:
        first_day = date(days[0].year, 1, 1)
        ytd = net_of(days_between(first_day, days[-1]), filters)
        result["Net Sales YTD"] = ytd
        previous = last_year(days)
        if previous:
            net_ly = net_of(previous, filters)
            first_day = date(previous[0].year, 1, 1)
            ytd_ly = net_of(days_between(first_day, previous[-1]), filters)
            result["Net Sales LY"] = net_ly
            result["YoY Growth %"] = divide(net - net_ly, net_ly)
            result["Net Sales YTD LY"] = ytd_ly
            result["YTD Growth %"] = divide(ytd - ytd_ly, ytd_ly)
    return result


# ---------- The checks ----------

def sales_checks():
    """Return the rows of result 1: check, sort, item and measures."""
    rows = [(1, 0, "Full period", sales_measures(ALL_DAYS, {}))]
    for year, days in YEAR_DAYS.items():
        rows.append((2, year, str(year), sales_measures(days, {})))
    for store in sorted(STORE_NAME.values()):
        rows.append((4, 0, store, sales_measures(YEAR_DAYS[2025], {"store": store})))
    categories = sorted(set(CATEGORY.values()))
    by_category = {name: sales_measures(ALL_DAYS, {"category": name}) for name in categories}
    for name in categories:
        rows.append((5, 0, name, by_category[name]))
    products = []
    for name in PRODUCT_NAME.values():
        products.append((name, sales_measures(ALL_DAYS, {"product": name})))
    products.sort(key=lambda item: -item[1]["Gross Profit"])
    for rank, (name, values) in enumerate(products, start=1):
        if rank <= 10 or rank > len(products) - 10:
            rows.append((6, rank, name, values))
    for order, level in base.LEVELS.items():
        rows.append((7, order, level, sales_measures(ALL_DAYS, {"level": level})))
    for name in ("Weekday", "Weekend"):
        days = [day for day in ALL_DAYS if base.day_type(day) == name]
        rows.append((8, 0, name, sales_measures(days, {})))
    bills = sum(values["Total Bills"] for values in by_category.values())
    rows.append((12, 0, "Sum of bills by category", {"Total Bills": bills}))
    return rows


def target_checks():
    """Return the rows of result 2: check, sort, item and measures."""
    rows = []
    for year, days in YEAR_DAYS.items():
        rows.append((2, year, str(year), target_measures(days, {})))
    for month in sorted({day.replace(day=1) for day in ALL_DAYS}):
        name = f"{base.MONTHS[month.month - 1]} {month.year}"
        days = days_between(month, month_end(month))
        rows.append((3, month.year * 100 + month.month, name, target_measures(days, {})))
    year_2025 = YEAR_DAYS[2025]
    for store in sorted(STORE_NAME.values()):
        rows.append((4, 0, store, target_measures(year_2025, {"store": store})))
    rows.append((9, 0, "Full period", target_measures(ALL_DAYS, {})))

    periods = [
        (10, 1, "One day: 15 Aug 2025", date(2025, 8, 15), date(2025, 8, 15)),
        (10, 2, "Half a month: 1 to 15 Aug 2025", date(2025, 8, 1), date(2025, 8, 15)),
        (10, 3, "One and a half months: 1 Aug to 15 Sep 2025", date(2025, 8, 1), date(2025, 9, 15)),
        (11, 1, "2024 alone", date(2024, 1, 1), date(2024, 12, 31)),
        (11, 2, "Both years together", date(2024, 1, 1), date(2025, 12, 31)),
        (11, 3, "February 2025", date(2025, 2, 1), date(2025, 2, 28)),
        (11, 4, "One day: 28 Feb 2025", date(2025, 2, 28), date(2025, 2, 28)),
        (11, 5, "One day: 10 Mar 2025", date(2025, 3, 10), date(2025, 3, 10)),
    ]
    for check, sort, item, first, last in periods:
        rows.append((check, sort, item, target_measures(days_between(first, last), {})))
    weekends = [day for day in ALL_DAYS if base.day_type(day) == "Weekend"]
    rows.append((10, 4, "Weekends only", target_measures(weekends, {})))
    selections = [
        (5, "One category in 2025", {"category": "Grocery"}),
        (6, "One product in 2025", {"product": "Basmati Rice 5 kg"}),
        (7, "One discount level in 2025", {"level": "Up to 10%"}),
    ]
    for sort, item, filters in selections:
        rows.append((10, sort, item, target_measures(year_2025, filters)))
    return sorted(rows, key=lambda row: row[:3])


# ---------- Output ----------

def show_value(value):
    """Turn a value into text. A blank is an empty text."""
    if value is None:
        return ""
    if isinstance(value, Decimal):
        # Money has 2 decimals. A longer value is a ratio or an average.
        if value == value.quantize(Decimal("0.01")):
            return f"{value:.2f}"
        return f"{value:.8f}"
    return str(value)


def print_table(title, columns, rows):
    """Print the rows with a tab between the columns."""
    print(title)
    print("\t".join(["Check", "Sort", "Item"] + columns))
    for check, sort, item, values in rows:
        cells = [str(check), str(sort), item]
        for column in columns:
            cells.append(show_value(values.get(column)))
        print("\t".join(cells))
    print()


def main():
    """Print both tables and compare the totals with the approved totals."""
    sales_rows = sales_checks()
    target_rows = target_checks()
    print_table("RESULT 1: SALES AND PROFIT", SALES_COLUMNS, sales_rows)
    print_table("RESULT 2: TARGETS AND TIME", TARGET_COLUMNS, target_rows)

    full_sales = next(row[3] for row in sales_rows if row[0] == 1)
    full_target = next(row[3] for row in target_rows if row[0] == 9)
    year_2025 = next(row[3] for row in target_rows if row[:2] == (2, 2025))
    leap_day = net_of([date(2024, 2, 29)], {})
    february = net_of(days_between(date(2024, 2, 1), date(2024, 2, 28)), {})
    print("FEBRUARY 2024, USED AS LAST YEAR FOR FEBRUARY 2025")
    print(f"1 to 28 February 2024     {february}")
    print(f"29 February 2024          {leap_day}")
    print(f"1 to 29 February 2024     {february + leap_day}")
    print()

    approved = raw.APPROVED_TOTALS
    passed = (
        all(full_sales[name] == approved[name] for name in APPROVED_SALES)
        and all(full_target[name] == approved[name] for name in APPROVED_TARGETS)
        and round(full_sales["Profit Margin %"], 6) == Decimal("0.290130")
        and year_2025["Net Sales LY"] == approved["Net Sales 2024"]
    )
    if not passed:
        raise SystemExit("FAIL  The totals do not equal the approved totals.")
    print("PASS  The totals equal the approved totals.")


if __name__ == "__main__":
    main()
