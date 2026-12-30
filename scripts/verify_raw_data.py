"""Check the 4 raw CSV files and calculate the reference totals.

This script reads only the CSV files. It does not use the generator.
Run from the project folder: python scripts/verify_raw_data.py
"""

import csv
import io
import re
from collections import Counter
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from functools import cache
from pathlib import Path

RAW_FOLDER = Path(__file__).resolve().parent.parent / "data" / "raw"
RUPEE = "\u20b9"

COLUMNS = {
    "sales.csv": [
        "bill_id",
        "sale_date",
        "store_id",
        "product_id",
        "quantity",
        "unit_price",
        "discount_amount",
        "unit_cost",
    ],
    "products.csv": ["product_id", "product_name", "category"],
    "stores.csv": ["store_id", "store_name", "region", "state", "city", "store_type"],
    "targets.csv": ["store_id", "target_month", "sales_target"],
}

# Rows without duplicates.
BASE_ROWS = {"sales.csv": 66246, "products.csv": 100, "stores.csv": 20, "targets.csv": 480}

# Approved totals after cleaning, from docs/03_data_design.md.
# They find a wrong value that still has a correct format.
APPROVED_TOTALS = {
    "Sales rows": 66206,
    "Net Sales": Decimal("60828227.05"),
    "Total Cost": Decimal("43180135.93"),
    "Gross Profit": Decimal("17648091.12"),
    "Total Bills": 30388,
    "Units Sold": 107618,
    "Total Discount": Decimal("4413594.95"),
    "Sales Target": Decimal("61012500.00"),
    "Net Sales 2024": Decimal("29455764.55"),
    "Net Sales 2025": Decimal("31372462.50"),
    "Store Months Met": 247,
    "Store Months Close": 131,
    "Store Months Missed": 102,
    "Rejected rows": 40,
    "Rejected value": Decimal("33171.20"),
}

# The 15 deliberate problems and their exact counts.
EXPECTED_PROBLEMS = {
    ("sales.csv", "exact duplicate"): 150,
    ("sales.csv", "blank discount"): 200,
    ("sales.csv", "DD-MM-YYYY date"): 2000,
    ("sales.csv", "untidy product_id"): 100,
    ("sales.csv", "negative quantity"): 50,
    ("sales.csv", "price as text"): 150,
    ("sales.csv", "unknown store_id"): 40,
    ("products.csv", "category spelling"): 6,
    ("products.csv", "spaces in name"): 5,
    ("products.csv", "exact duplicate"): 2,
    ("stores.csv", "old city name"): 2,
    ("stores.csv", "region letter case"): 2,
    ("targets.csv", "Mon-YYYY month"): 48,
    ("targets.csv", "target with separators"): 20,
    ("targets.csv", "exact duplicate"): 4,
}

# Correct values, written again here so that this check is independent.
CATEGORY_FIXES = {
    "electronics": "Electronics",
    "Groceries": "Grocery",
    "CLOTHING": "Clothing",
    "Foot wear": "Footwear",
    "Home and Kitchen": "Home & Kitchen",
    "beauty & care": "Beauty & Care",
}
CATEGORIES = {
    "Electronics",
    "Grocery",
    "Clothing",
    "Footwear",
    "Home & Kitchen",
    "Beauty & Care",
    "Sports & Fitness",
    "Stationery & Toys",
}
CITY_FIXES = {"Bangalore": "Bengaluru", "Bombay": "Mumbai"}
CITY_PLACES = {
    "Delhi": ("Delhi", "North"),
    "Jaipur": ("Rajasthan", "North"),
    "Lucknow": ("Uttar Pradesh", "North"),
    "Chandigarh": ("Chandigarh", "North"),
    "Bengaluru": ("Karnataka", "South"),
    "Chennai": ("Tamil Nadu", "South"),
    "Hyderabad": ("Telangana", "South"),
    "Kolkata": ("West Bengal", "East"),
    "Bhubaneswar": ("Odisha", "East"),
    "Mumbai": ("Maharashtra", "West"),
    "Pune": ("Maharashtra", "West"),
    "Ahmedabad": ("Gujarat", "West"),
}
REGIONS = {"North", "South", "East", "West"}
STORE_TYPES = {"Flagship", "Standard", "Express"}

# Allowed text formats.
PLAIN_MONEY = re.compile(r"\d+\.\d{2}")
SEPARATED_MONEY = re.compile(r"\d{1,2}(,\d{2})*,\d{3}\.\d{2}")
ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
DAY_FIRST_DATE = re.compile(r"\d{2}-\d{2}-\d{4}")
MONTH_NAME = re.compile(r"[A-Z][a-z]{2}-\d{4}")

results = []


def report(name, passed, detail=""):
    """Print one PASS or FAIL line."""
    results.append(passed)
    word = "PASS" if passed else "FAIL"
    print(f"{word}  {name}  {detail}".rstrip())


# ---------- Read the files ----------

def read_csv(file_name):
    """Read one CSV file and check its file format. A missing or unreadable file has no rows."""
    try:
        data = (RAW_FOLDER / file_name).read_bytes()
        text = data.decode("utf-8-sig")
    except (OSError, UnicodeDecodeError):
        return [], False
    rows = list(csv.DictReader(io.StringIO(text, newline="")))
    good_format = (
        bool(rows)
        and data.startswith(b"\xef\xbb\xbf")
        and b"\r" not in data
        and data.endswith(b"\n")
        and list(rows[0]) == COLUMNS[file_name]
        and all(None not in row and None not in row.values() for row in rows)
    )
    return rows, good_format


@cache
def parse_date(text, pattern):
    """Turn text into a date. Return None if it is not a real date."""
    try:
        return datetime.strptime(text, pattern).date()
    except ValueError:
        return None


# ---------- Clean one row, and list its problems ----------
# Each function returns: clean row, planned problems, unexpected problems.

def clean_product(row):
    """Clean one product row."""
    problems = []
    unexpected = []
    clean = dict(row)
    if row["category"] in CATEGORY_FIXES:
        problems.append("category spelling")
        clean["category"] = CATEGORY_FIXES[row["category"]]
    if clean["category"] not in CATEGORIES:
        unexpected.append("category")
    if row["product_name"] != row["product_name"].strip():
        problems.append("spaces in name")
        clean["product_name"] = row["product_name"].strip()
    if not clean["product_name"] or "  " in clean["product_name"]:
        unexpected.append("product_name")
    if not re.fullmatch(r"P\d{3}", row["product_id"]):
        unexpected.append("product_id")
    return clean, problems, unexpected


def clean_store(row):
    """Clean one store row."""
    problems = []
    unexpected = []
    clean = dict(row)
    if row["city"] in CITY_FIXES:
        problems.append("old city name")
        clean["city"] = CITY_FIXES[row["city"]]
    if row["region"] not in REGIONS and row["region"].title() in REGIONS:
        problems.append("region letter case")
        clean["region"] = row["region"].title()
    if CITY_PLACES.get(clean["city"]) != (clean["state"], clean["region"]):
        unexpected.append("city, state or region")
    if row["store_type"] not in STORE_TYPES:
        unexpected.append("store_type")
    if not re.fullmatch(r"S\d{2}", row["store_id"]):
        unexpected.append("store_id")
    if not row["store_name"] or row["store_name"] != row["store_name"].strip():
        unexpected.append("store_name")
    return clean, problems, unexpected


def clean_target(row, store_ids):
    """Clean one target row."""
    problems = []
    unexpected = []
    clean = dict(row)
    if MONTH_NAME.fullmatch(row["target_month"]):
        problems.append("Mon-YYYY month")
        clean["target_month"] = parse_date(row["target_month"], "%b-%Y")
    elif ISO_DATE.fullmatch(row["target_month"]):
        clean["target_month"] = parse_date(row["target_month"], "%Y-%m-%d")
    else:
        clean["target_month"] = None
    month = clean["target_month"]
    if month is None or month.day != 1 or month.year not in (2024, 2025):
        unexpected.append("target_month")
    if SEPARATED_MONEY.fullmatch(row["sales_target"]):
        problems.append("target with separators")
    elif not PLAIN_MONEY.fullmatch(row["sales_target"]):
        unexpected.append("sales_target")
    if not unexpected:
        clean["sales_target"] = Decimal(row["sales_target"].replace(",", ""))
        if clean["sales_target"] <= 0:
            unexpected.append("sales_target")
    if row["store_id"] not in store_ids:
        unexpected.append("store_id")
    return clean, problems, unexpected


def clean_sale(row, product_ids, store_ids):
    """Clean one sales row."""
    problems = []
    unexpected = []
    clean = dict(row)

    if ISO_DATE.fullmatch(row["sale_date"]):
        clean["sale_date"] = parse_date(row["sale_date"], "%Y-%m-%d")
    elif DAY_FIRST_DATE.fullmatch(row["sale_date"]):
        problems.append("DD-MM-YYYY date")
        clean["sale_date"] = parse_date(row["sale_date"], "%d-%m-%Y")
    else:
        clean["sale_date"] = None
    if clean["sale_date"] is None or clean["sale_date"].year not in (2024, 2025):
        unexpected.append("sale_date")

    clean["product_id"] = row["product_id"].strip().upper()
    if clean["product_id"] != row["product_id"]:
        problems.append("untidy product_id")
    if clean["product_id"] not in product_ids:
        unexpected.append("product_id")

    if row["store_id"] not in store_ids:
        if re.fullmatch(r"S\d{2}", row["store_id"]):
            problems.append("unknown store_id")
        else:
            unexpected.append("store_id")

    if not re.fullmatch(r"B\d{6}", row["bill_id"]):
        unexpected.append("bill_id")

    if re.fullmatch(r"-?[1-9]\d*", row["quantity"]):
        clean["quantity"] = abs(int(row["quantity"]))
        if row["quantity"].startswith("-"):
            problems.append("negative quantity")
    else:
        unexpected.append("quantity")

    price = row["unit_price"]
    if price.startswith(RUPEE) and SEPARATED_MONEY.fullmatch(price[1:]):
        problems.append("price as text")
        price = price[1:].replace(",", "")
    if PLAIN_MONEY.fullmatch(price):
        clean["unit_price"] = Decimal(price)
    else:
        unexpected.append("unit_price")

    if row["discount_amount"] == "":
        problems.append("blank discount")
        clean["discount_amount"] = Decimal("0.00")
    elif PLAIN_MONEY.fullmatch(row["discount_amount"]):
        clean["discount_amount"] = Decimal(row["discount_amount"])
    else:
        unexpected.append("discount_amount")

    if PLAIN_MONEY.fullmatch(row["unit_cost"]):
        clean["unit_cost"] = Decimal(row["unit_cost"])
    else:
        unexpected.append("unit_cost")

    if not unexpected:
        gross = clean["quantity"] * clean["unit_price"]
        if clean["unit_price"] <= 0 or clean["unit_cost"] <= 0:
            unexpected.append("price or cost is not above 0")
        if clean["discount_amount"] > gross:
            unexpected.append("discount is above the line value")
    return clean, problems, unexpected


def clean_file(file_name, rows, clean_row):
    """Clean every row, count the problems and keep one copy of duplicates."""
    copies = Counter(tuple(row.values()) for row in rows)
    problem_count = Counter()
    seen = set()
    clean_rows = []
    crowded = 0
    unexpected_rows = []
    for row in rows:
        key = tuple(row.values())
        clean, problems, unexpected = clean_row(row)
        if copies[key] > 2:
            unexpected.append("more than 2 copies")
        if len(problems) + (copies[key] > 1) > 1:
            crowded += 1
        if unexpected:
            unexpected_rows.append((unexpected, key))
        if key in seen:
            problem_count[(file_name, "exact duplicate")] += 1
            continue
        seen.add(key)
        for problem in problems:
            problem_count[(file_name, problem)] += 1
        clean_rows.append(clean)
    return clean_rows, problem_count, crowded, unexpected_rows


# ---------- Reference totals ----------

def net_sales(row):
    """Net sales of one clean sales row."""
    return row["quantity"] * row["unit_price"] - row["discount_amount"]


def print_totals(sales, targets):
    """Print totals in the same format as generate_data.py."""
    # Decimal keeps exact paise. Float can add tiny rounding errors.
    net = sum(net_sales(row) for row in sales)
    cost = sum(row["quantity"] * row["unit_cost"] for row in sales)
    print(f"Sales rows        {len(sales)}")
    print(f"Net Sales         {net}")
    print(f"Total Cost        {cost}")
    print(f"Gross Profit      {net - cost}")
    print(f"Profit Margin %   {(net - cost) / net * 100:.4f}")
    print(f"Total Bills       {len({row['bill_id'] for row in sales})}")
    print(f"Units Sold        {sum(row['quantity'] for row in sales)}")
    print(f"Total Discount    {sum(row['discount_amount'] for row in sales)}")
    print(f"Sales Target      {sum(row['sales_target'] for row in targets)}")
    for year in (2024, 2025):
        year_net = sum(net_sales(row) for row in sales if row["sale_date"].year == year)
        print(f"Net Sales {year}    {year_net}")


def count_status(sales, targets):
    """Count Met, Close and Missed store-months, using exact values."""
    monthly = Counter()
    for row in sales:
        monthly[(row["store_id"], row["sale_date"].replace(day=1))] += net_sales(row)
    status = Counter()
    for row in targets:
        actual = monthly[(row["store_id"], row["target_month"])]
        if actual >= row["sales_target"]:
            status["Met"] += 1
        elif actual >= row["sales_target"] * Decimal("0.9"):
            status["Close"] += 1
        else:
            status["Missed"] += 1
    return status


def print_status(sales, targets):
    """Print the number of Met, Close and Missed store-months."""
    status = count_status(sales, targets)
    for name in ("Met", "Close", "Missed"):
        print(f"Status {name:<10} {status[name]}")


def calculate_totals(accepted, rejected, targets):
    """Calculate every total that has an approved value."""
    status = count_status(accepted, targets)
    net = sum(net_sales(row) for row in accepted)
    cost = sum(row["quantity"] * row["unit_cost"] for row in accepted)
    totals = {
        "Sales rows": len(accepted),
        "Net Sales": net,
        "Total Cost": cost,
        "Gross Profit": net - cost,
        "Total Bills": len({row["bill_id"] for row in accepted}),
        "Units Sold": sum(row["quantity"] for row in accepted),
        "Total Discount": sum(row["discount_amount"] for row in accepted),
        "Sales Target": sum(row["sales_target"] for row in targets),
        "Rejected rows": len(rejected),
        "Rejected value": sum(net_sales(row) for row in rejected),
    }
    for year in (2024, 2025):
        rows = [row for row in accepted if row["sale_date"].year == year]
        totals[f"Net Sales {year}"] = sum(net_sales(row) for row in rows)
    for name in ("Met", "Close", "Missed"):
        totals[f"Store Months {name}"] = status[name]
    return totals


# ---------- Main steps ----------

def main():
    """Run every check, then print the reference totals."""
    results.clear()
    raw = {}
    for file_name in COLUMNS:
        raw[file_name], good_format = read_csv(file_name)
        report(f"File format of {file_name}", good_format, "exists, UTF-8 with BOM, \\n, columns, rows")
    if not all(results):
        raise SystemExit("Stopped, because a file cannot be used.")

    product_ids = {row["product_id"] for row in raw["products.csv"]}
    store_ids = {row["store_id"] for row in raw["stores.csv"]}
    cleaners = {
        "sales.csv": lambda row: clean_sale(row, product_ids, store_ids),
        "products.csv": clean_product,
        "stores.csv": clean_store,
        "targets.csv": lambda row: clean_target(row, store_ids),
    }
    clean = {}
    found = Counter()
    crowded = 0
    unexpected = []
    for file_name, rows in raw.items():
        clean[file_name], counts, crowded_rows, odd_rows = clean_file(
            file_name, rows, cleaners[file_name]
        )
        found.update(counts)
        crowded += crowded_rows
        unexpected += odd_rows

    print("\n1. ROWS PER FILE")
    for file_name, rows in raw.items():
        duplicates = EXPECTED_PROBLEMS.get((file_name, "exact duplicate"), 0)
        base = len(rows) - duplicates
        passed = base == BASE_ROWS[file_name] and len(clean[file_name]) == base
        report(file_name, passed, f"{base} base + {duplicates} duplicates = {len(rows)}")

    print("\n2. DELIBERATE PROBLEMS")
    for key, expected in EXPECTED_PROBLEMS.items():
        report(f"{key[0]}: {key[1]}", found[key] == expected, f"{found[key]} of {expected}")

    print("\n3 AND 4. NOTHING ELSE IS WRONG")
    report("No row has more than one problem", crowded == 0, f"{crowded} rows")
    report("No unexpected problem", not unexpected, f"{len(unexpected)} rows")
    for item in unexpected[:5]:
        print("     ", ascii(item))
    if unexpected:
        raise SystemExit("Stopped, because the totals would not be reliable.")
    sales = clean["sales.csv"]
    targets = clean["targets.csv"]
    accepted = [row for row in sales if row["store_id"] in store_ids]
    rejected = [row for row in sales if row["store_id"] not in store_ids]
    report("product_id is unique after cleaning", (
        len(product_ids) == len(clean["products.csv"])
    ))
    report("product_name is unique after cleaning", (
        len({row["product_name"] for row in clean["products.csv"]}) == len(product_ids)
    ))
    report("store_id is unique after cleaning", len(store_ids) == len(clean["stores.csv"]))

    print("\n5. MONTHS AND STORES")
    store_months = {(row["store_id"], row["sale_date"].replace(day=1)) for row in accepted}
    target_months = {(row["store_id"], row["target_month"]) for row in targets}
    months = {month for _, month in store_months}
    stores = {store_id for store_id, _ in store_months}
    report("24 months and 20 stores in sales", len(months) == 24 and len(stores) == 20)
    report("Sales in all 480 store-months", len(store_months) == 480)
    report("One target for each of the same 480 store-months", (
        target_months == store_months and len(targets) == 480
    ))

    print("\n6 AND 7. BILLS")
    bill_owners = defaultdict(set)
    for row in accepted:
        bill_owners[row["bill_id"]].add((row["store_id"], row["sale_date"]))
    report("Every bill has one store and one date", (
        all(len(owners) == 1 for owners in bill_owners.values())
    ))
    keys = {(row["bill_id"], row["product_id"]) for row in sales}
    report("A product appears once per bill", len(keys) == len(sales))
    all_bills = {row["bill_id"] for row in sales}
    report("Rejected rows never remove a whole bill", all_bills == set(bill_owners))

    print("\n8. APPROVED TOTALS")
    totals = calculate_totals(accepted, rejected, targets)
    for name, expected in APPROVED_TOTALS.items():
        report(name, totals[name] == expected, f"{totals[name]} of {expected}")

    print("\nROWS AFTER CLEANING")
    print(f"sales             {len(accepted)}")
    print(f"products          {len(clean['products.csv'])}")
    print(f"stores            {len(clean['stores.csv'])}")
    print(f"targets           {len(targets)}")
    print(f"rejected sales    {len(rejected)}")

    print("\nREFERENCE TOTALS (after cleaning, without the rejected rows)")
    print_totals(accepted, targets)
    print_status(accepted, targets)
    print(f"\nRejected value    {sum(net_sales(row) for row in rejected)}")

    print("\nCLEANED ROWS PLUS REJECTED ROWS (must equal the clean base totals)")
    print_totals(sales, targets)

    print(f"\n{results.count(True)} PASS, {results.count(False)} FAIL")
    if not all(results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
