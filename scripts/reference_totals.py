"""Print the reference totals for the data model checks in Objective 5.

This script only reads the raw CSV files. It uses the same planned fixes as
verify_raw_data.py. The output has the same order as powerbi/dax/model_checks.dax.
Run from the project folder: python scripts/reference_totals.py
"""

import sys
from collections import Counter
from datetime import date
from datetime import timedelta
from decimal import ROUND_HALF_UP
from decimal import Decimal

# Do not create a cache folder when the next file is imported.
sys.dont_write_bytecode = True

import verify_raw_data as raw

START_DATE = date(2024, 1, 1)
END_DATE = date(2025, 12, 31)
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
LEVELS = {1: "No discount", 2: "Up to 10%", 3: "Above 10% to 20%", 4: "Above 20%"}


def load_clean_tables():
    """Read the CSV files, apply the planned fixes and drop unknown stores."""
    tables = {}
    for file_name in raw.COLUMNS:
        tables[file_name], good_format = raw.read_csv(file_name)
        if not good_format:
            raise SystemExit(f"FAIL  {file_name} cannot be used. Run scripts/verify_raw_data.py.")
    products_raw = tables["products.csv"]
    stores_raw = tables["stores.csv"]
    targets_raw = tables["targets.csv"]
    sales_raw = tables["sales.csv"]
    product_ids = {row["product_id"] for row in products_raw}
    store_ids = {row["store_id"] for row in stores_raw}

    products = raw.clean_file("products.csv", products_raw, raw.clean_product)[0]
    stores = raw.clean_file("stores.csv", stores_raw, raw.clean_store)[0]
    targets = raw.clean_file(
        "targets.csv", targets_raw, lambda row: raw.clean_target(row, store_ids)
    )[0]
    sales = raw.clean_file(
        "sales.csv", sales_raw, lambda row: raw.clean_sale(row, product_ids, store_ids)
    )[0]
    sales = [row for row in sales if row["store_id"] in store_ids]
    return products, stores, targets, sales


def discount_order(row):
    """Return the discount level of one sales row as a number from 1 to 4."""
    gross = row["quantity"] * row["unit_price"]
    percent = row["discount_amount"] / gross * 100
    percent = percent.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    if percent == 0:
        return 1
    if percent <= 10:
        return 2
    if percent <= 20:
        return 3
    return 4


def day_type(day):
    """Return Weekend for Saturday and Sunday, and Weekday for other days."""
    if day.weekday() >= 5:
        return "Weekend"
    return "Weekday"


def show(check, item, count="", net="", target=""):
    """Print one line of the result."""
    print(f"{check:<6}{item:<32}{count:>8}{net:>16}{target:>16}")


def main():
    """Calculate and print the totals of all 8 checks."""
    products, stores, targets, sales = load_clean_tables()
    all_days = []
    day = START_DATE
    while day <= END_DATE:
        all_days.append(day)
        day += timedelta(days=1)

    known_days = set(all_days)
    region_of = {row["store_id"]: row["region"] for row in stores}
    category_of = {row["product_id"]: row["category"] for row in products}
    net_region = Counter()
    net_category = Counter()
    net_month = Counter()
    net_level = Counter()
    net_day_type = Counter()
    rows_level = Counter()
    for row in sales:
        net = raw.net_sales(row)
        net_region[region_of[row["store_id"]]] += net
        net_category[category_of[row["product_id"]]] += net
        net_month[row["sale_date"].replace(day=1)] += net
        net_level[discount_order(row)] += net
        rows_level[discount_order(row)] += 1
        net_day_type[day_type(row["sale_date"])] += net
    target_region = Counter()
    target_month = Counter()
    for row in targets:
        target_region[region_of[row["store_id"]]] += row["sales_target"]
        target_month[row["target_month"]] += row["sales_target"]
    days_of_type = Counter(day_type(day) for day in all_days)
    total_net = sum(net_region.values())
    total_target = sum(target_region.values())

    show("Check", "Item", "Count", "Net Sales", "Sales Target")
    show(1, "Rows: Sales", len(sales))
    show(1, "Rows: Targets", len(targets))
    show(1, "Rows: Products", len(products))
    show(1, "Rows: Stores", len(stores))
    show(1, "Rows: Date", len(all_days))
    show(1, "Date: different dates", len(set(all_days)))
    show(1, "Date: days from first to last", (END_DATE - START_DATE).days + 1)
    for region in sorted(net_region):
        show(2, region, "", net_region[region], target_region[region])
    for category in sorted(net_category):
        show(3, category, "", net_category[category])
    for month in sorted(net_month):
        name = f"{MONTHS[month.month - 1]} {month.year}"
        show(4, name, "", net_month[month], target_month[month])
    for level in sorted(net_level):
        show(5, LEVELS[level], rows_level[level], net_level[level])
    for name in sorted(net_day_type):
        show(6, name, days_of_type[name], net_day_type[name])
    show(7, "Sales without Products", sum(row["product_id"] not in category_of for row in sales))
    show(7, "Sales without Stores", sum(row["store_id"] not in region_of for row in sales))
    show(7, "Sales without Date", sum(row["sale_date"] not in known_days for row in sales))
    show(7, "Targets without Stores", sum(row["store_id"] not in region_of for row in targets))
    show(7, "Targets without Date", sum(row["target_month"] not in known_days for row in targets))
    show(8, "Grand total", "", total_net, total_target)

    approved = raw.APPROVED_TOTALS
    groups = [net_region, net_category, net_month, net_level, net_day_type]
    passed = (
        len(sales) == approved["Sales rows"]
        and all(sum(group.values()) == approved["Net Sales"] for group in groups)
        and sum(target_region.values()) == approved["Sales Target"]
        and sum(target_month.values()) == approved["Sales Target"]
    )
    print()
    if not passed:
        raise SystemExit("FAIL  The totals do not equal the approved totals.")
    print("PASS  Every breakdown adds up to the approved totals.")


if __name__ == "__main__":
    main()
