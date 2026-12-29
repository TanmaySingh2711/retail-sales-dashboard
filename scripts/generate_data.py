"""Create the synthetic CSV files for the Retail Sales Dashboard.

The company is fictional. No real sales data is used.
Run from the project folder: python scripts/generate_data.py
"""

import csv
import random
from collections import Counter
from collections import defaultdict
from datetime import date
from datetime import timedelta
from decimal import ROUND_HALF_UP
from decimal import Decimal
from pathlib import Path

# ---------- Fixed settings ----------

SEED = 2024
START_DATE = date(2024, 1, 1)
END_DATE = date(2025, 12, 31)
RAW_FOLDER = Path(__file__).resolve().parent.parent / "data" / "raw"
CENT = Decimal("0.01")

# ---------- Exact number of deliberate problems ----------

SALES_DUPLICATES = 150
SALES_BLANK_DISCOUNTS = 200
SALES_OTHER_DATE_FORMAT = 2000
SALES_BAD_PRODUCT_IDS = 100
SALES_NEGATIVE_QUANTITIES = 50
SALES_TEXT_PRICES = 150
SALES_UNKNOWN_STORES = 40
PRODUCT_BAD_CATEGORIES = 6
PRODUCT_NAME_SPACES = 5
PRODUCT_DUPLICATES = 2
STORE_OLD_CITIES = 2
STORE_BAD_REGIONS = 2
TARGET_OTHER_MONTH_FORMAT = 48
TARGET_TEXT_AMOUNTS = 20
TARGET_DUPLICATES = 4

# ---------- Patterns built into the data ----------

# Average bills per day before the month, weekday and growth effects.
BILLS_PER_DAY = {"Flagship": 3.40, "Standard": 1.72, "Express": 1.20}

MONTH_FACTOR = {
    1: 0.95,
    2: 0.92,
    3: 0.95,
    4: 0.95,
    5: 1.00,
    6: 0.92,
    7: 0.92,
    8: 1.00,
    9: 1.00,
    10: 1.45,
    11: 1.40,
    12: 1.10,
}
WEEKDAY_FACTOR = 0.90
WEEKEND_FACTOR = 1.35

# Change in the number of bills in 2025.
NORMAL_GROWTH = 1.10
DECLINING_STORES = {"S04": 0.80, "S09": 0.78, "S13": 0.80, "S18": 0.76}

# Target compared with the expected sales of the store.
NORMAL_TARGET_RANGE = (0.88, 1.06)
HARD_TARGET_RANGE = (1.10, 1.25)
HARD_TARGET_STORES = {"S06", "S11", "S16"}

# Discount % and how often each one is used.
DISCOUNT_RATES = [0, 5, 10, 15, 20, 25]
DISCOUNT_WEIGHTS = [50, 10, 14, 12, 8, 6]

# Number of different products on a bill and how often it happens.
BASKET_SIZES = [1, 2, 3, 4, 5]
BASKET_WEIGHTS = [36, 31, 18, 10, 5]

# Lowest and highest unit cost as a share of the price.
COST_SHARE = {
    "Electronics": (0.82, 0.87),
    "Grocery": (0.80, 0.86),
    "Clothing": (0.48, 0.58),
    "Footwear": (0.52, 0.62),
    "Home & Kitchen": (0.55, 0.65),
    "Beauty & Care": (0.48, 0.60),
    "Sports & Fitness": (0.55, 0.65),
    "Stationery & Toys": (0.50, 0.62),
}

# How often a product of the category is chosen.
CATEGORY_WEIGHT = {
    "Electronics": 0.75,
    "Grocery": 2.40,
    "Clothing": 1.10,
    "Footwear": 0.65,
    "Home & Kitchen": 0.90,
    "Beauty & Care": 1.10,
    "Sports & Fitness": 0.65,
    "Stationery & Toys": 1.00,
}

# These products cost almost as much as their price.
THIN_PROFIT_PRODUCTS = {
    "Power Bank": 0.950,
    "USB Cable": 0.940,
    "Cooking Oil 1 L": 0.945,
    "Water Bottle": 0.925,
}

# ---------- Stores: name, region, state, city, type, size factor ----------

STORES = [
    ("S01", "Delhi Riverside", "North", "Delhi", "Delhi", "Flagship", 1.05),
    ("S02", "Delhi Garden Lane", "North", "Delhi", "Delhi", "Standard", 1.05),
    ("S03", "Jaipur Pink Arcade", "North", "Rajasthan", "Jaipur", "Standard", 0.95),
    ("S04", "Lucknow Old Bridge", "North", "Uttar Pradesh", "Lucknow", "Standard", 1.05),
    ("S05", "Chandigarh Green Square", "North", "Chandigarh", "Chandigarh", "Express", 1.02),
    ("S06", "Bengaluru Lake View", "South", "Karnataka", "Bengaluru", "Flagship", 1.00),
    ("S07", "Bengaluru Hill Road", "South", "Karnataka", "Bengaluru", "Standard", 1.08),
    ("S08", "Bengaluru Tech Corner", "South", "Karnataka", "Bengaluru", "Express", 1.05),
    ("S09", "Chennai Sea Breeze", "South", "Tamil Nadu", "Chennai", "Standard", 1.05),
    ("S10", "Chennai Temple Street", "South", "Tamil Nadu", "Chennai", "Express", 0.98),
    ("S11", "Hyderabad Pearl Plaza", "South", "Telangana", "Hyderabad", "Standard", 1.00),
    ("S12", "Hyderabad Rock Garden", "South", "Telangana", "Hyderabad", "Express", 1.00),
    ("S13", "Kolkata River Gate", "East", "West Bengal", "Kolkata", "Flagship", 0.95),
    ("S14", "Kolkata Tram Corner", "East", "West Bengal", "Kolkata", "Express", 1.00),
    ("S15", "Bhubaneswar Lotus Point", "East", "Odisha", "Bhubaneswar", "Standard", 0.92),
    ("S16", "Mumbai Harbour Point", "West", "Maharashtra", "Mumbai", "Express", 1.08),
    ("S17", "Mumbai Palm Avenue", "West", "Maharashtra", "Mumbai", "Flagship", 1.08),
    ("S18", "Pune Banyan Square", "West", "Maharashtra", "Pune", "Standard", 1.00),
    ("S19", "Pune Station Side", "West", "Maharashtra", "Pune", "Express", 0.98),
    ("S20", "Ahmedabad Kite Market", "West", "Gujarat", "Ahmedabad", "Standard", 0.98),
]

# ---------- Products: name and 2024 price in INR ----------

PRODUCTS = {
    "Electronics": [
        ("Bluetooth Speaker", 1799),
        ("Wireless Earbuds", 1999),
        ("Wired Headphones", 899),
        ("Power Bank", 1299),
        ("USB Cable", 299),
        ("Phone Charger", 699),
        ("Smart Watch", 3499),
        ("Computer Mouse", 599),
        ("Computer Keyboard", 1199),
        ("Web Camera", 2199),
        ("LED Desk Lamp", 999),
        ("Digital Alarm Clock", 799),
        ("Portable Radio", 1499),
    ],
    "Grocery": [
        ("Basmati Rice 5 kg", 649),
        ("Wheat Flour 5 kg", 279),
        ("Toor Dal 1 kg", 179),
        ("Cooking Oil 1 L", 169),
        ("Sugar 1 kg", 49),
        ("Tea Powder 500 g", 259),
        ("Coffee Powder 200 g", 349),
        ("Mixed Spices Pack", 229),
        ("Almonds 500 g", 499),
        ("Cashews 500 g", 549),
        ("Honey 500 g", 249),
        ("Breakfast Oats 1 kg", 199),
        ("Family Biscuit Pack", 99),
    ],
    "Clothing": [
        ("Cotton T-Shirt", 499),
        ("Formal Shirt", 1099),
        ("Denim Jeans", 1499),
        ("Chino Trousers", 1299),
        ("Cotton Kurta", 899),
        ("Printed Kurti", 799),
        ("Woollen Sweater", 1399),
        ("Rain Jacket", 1599),
        ("Track Pants", 699),
        ("Kids T-Shirt", 349),
        ("Cotton Socks Pack", 199),
        ("Leather Belt", 599),
        ("Cotton Scarf", 399),
    ],
    "Footwear": [
        ("Running Shoes", 2299),
        ("Walking Shoes", 1799),
        ("Formal Shoes", 2199),
        ("Casual Sneakers", 1699),
        ("Leather Sandals", 1199),
        ("Flip Flops", 299),
        ("Kids School Shoes", 899),
        ("Ethnic Juttis", 799),
        ("Canvas Shoes", 999),
        ("Sports Slides", 599),
        ("Ankle Boots", 2499),
        ("House Slippers", 249),
        ("Rain Boots", 849),
    ],
    "Home & Kitchen": [
        ("Steel Water Jug", 549),
        ("Non-Stick Pan", 1199),
        ("Pressure Cooker 3 L", 1699),
        ("Dinner Set 18 Pieces", 1999),
        ("Glass Tumbler Set", 449),
        ("Kitchen Knife Set", 699),
        ("Cotton Bedsheet", 999),
        ("Pillow Pair", 799),
        ("Bath Towel", 399),
        ("Storage Box Set", 649),
        ("Wall Clock", 599),
        ("Door Mat", 249),
    ],
    "Beauty & Care": [
        ("Herbal Shampoo", 299),
        ("Hair Conditioner", 319),
        ("Hair Oil", 199),
        ("Face Wash", 179),
        ("Body Lotion", 349),
        ("Sunscreen Cream", 449),
        ("Bath Soap Pack", 159),
        ("Toothpaste Pack", 189),
        ("Lip Balm", 129),
        ("Perfume 50 ml", 799),
        ("Shaving Kit", 599),
        ("Hand Wash Refill", 99),
    ],
    "Sports & Fitness": [
        ("Yoga Mat", 799),
        ("Skipping Rope", 249),
        ("Dumbbell Pair 5 kg", 1499),
        ("Cricket Bat", 1799),
        ("Tennis Ball Pack", 299),
        ("Football", 899),
        ("Badminton Racket Pair", 1099),
        ("Resistance Band Set", 599),
        ("Water Bottle", 399),
        ("Gym Bag", 999),
        ("Cycling Helmet", 1399),
        ("Knee Support", 449),
    ],
    "Stationery & Toys": [
        ("Notebook Pack", 249),
        ("Ball Pen Pack", 99),
        ("Colour Pencil Set", 199),
        ("Geometry Box", 179),
        ("School Backpack", 1199),
        ("Desk Organiser", 399),
        ("Building Blocks", 899),
        ("Jigsaw Puzzle", 449),
        ("Soft Toy", 599),
        ("Board Game", 699),
        ("Remote Control Car", 1299),
        ("Art Paint Set", 349),
    ],
}

# ---------- Column names ----------

SALES_COLUMNS = [
    "bill_id",
    "sale_date",
    "store_id",
    "product_id",
    "quantity",
    "unit_price",
    "discount_amount",
    "unit_cost",
]
PRODUCT_COLUMNS = ["product_id", "product_name", "category"]
STORE_COLUMNS = ["store_id", "store_name", "region", "state", "city", "store_type"]
TARGET_COLUMNS = ["store_id", "target_month", "sales_target"]


# ---------- Small helpers ----------

def money(value):
    """Round a value to 2 decimals and return a Decimal."""
    return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)


def net_sales(row):
    """Net sales of one clean sales row."""
    return row["quantity"] * row["unit_price"] - row["discount_amount"]


def add_commas(amount):
    """Write an amount with Indian separators, such as 1,25,000.00."""
    whole, decimals = str(amount).split(".")
    last_three = whole[-3:]
    rest = whole[:-3]
    groups = []
    while rest:
        groups.insert(0, rest[-2:])
        rest = rest[:-2]
    groups.append(last_three)
    return ",".join(groups) + "." + decimals


def all_dates():
    """List every date in the period."""
    days = (END_DATE - START_DATE).days + 1
    return [START_DATE + timedelta(days=number) for number in range(days)]


# ---------- Clean base data ----------

def make_stores():
    """Create the 20 store rows."""
    rows = []
    for store_id, name, region, state, city, store_type, _ in STORES:
        row = {
            "store_id": store_id,
            "store_name": name,
            "region": region,
            "state": state,
            "city": city,
            "store_type": store_type,
        }
        rows.append(row)
    return rows


def make_products(rng):
    """Create the 100 product rows, their prices and their popularity."""
    rows = []
    prices = {}
    weights = []
    for category, items in PRODUCTS.items():
        for name, price_2024 in items:
            product_id = f"P{len(rows) + 1:03d}"
            row = {
                "product_id": product_id,
                "product_name": name,
                "category": category,
            }
            rows.append(row)
            low, high = COST_SHARE[category]
            share = THIN_PROFIT_PRODUCTS.get(name, rng.uniform(low, high))
            price_2025 = round(price_2024 * rng.uniform(1.02, 1.06))
            cost_2024 = price_2024 * share
            cost_2025 = price_2025 * share * rng.uniform(0.995, 1.015)
            prices[product_id] = {
                2024: (money(price_2024), money(cost_2024)),
                2025: (money(price_2025), money(cost_2025)),
            }
            weights.append(CATEGORY_WEIGHT[category] * rng.uniform(0.6, 1.4))
    return rows, prices, weights


def expected_bills(store, day):
    """Average number of bills for one store on one day. Never below 1."""
    store_id = store[0]
    bills = BILLS_PER_DAY[store[5]] * store[6]
    bills *= MONTH_FACTOR[day.month]
    if day.weekday() >= 5:
        bills *= WEEKEND_FACTOR
    else:
        bills *= WEEKDAY_FACTOR
    if day.year == 2025:
        bills *= DECLINING_STORES.get(store_id, NORMAL_GROWTH)
    return max(1.0, bills)


def choose_quantity(rng, category):
    """Choose the units on one line. Grocery lines are larger."""
    if category == "Grocery":
        return rng.choices([1, 2, 3, 4, 5], [30, 30, 20, 12, 8])[0]
    return rng.choices([1, 2, 3], [74, 20, 6])[0]


def make_sales(rng, products, prices, weights):
    """Create all clean sales rows, one row per product on a bill."""
    rows = []
    bill_number = 0
    category_of = {row["product_id"]: row["category"] for row in products}
    product_ids = list(category_of)
    for day in all_dates():
        for store in STORES:
            average = expected_bills(store, day)
            bills = int(average)
            # The decimal part becomes the chance of one more bill.
            if rng.random() < average - bills:
                bills += 1
            for _ in range(bills):
                bill_number += 1
                basket_size = rng.choices(BASKET_SIZES, BASKET_WEIGHTS)[0]
                basket = []
                while len(basket) < basket_size:
                    product_id = rng.choices(product_ids, weights)[0]
                    if product_id not in basket:
                        basket.append(product_id)
                for product_id in basket:
                    price, cost = prices[product_id][day.year]
                    quantity = choose_quantity(rng, category_of[product_id])
                    rate = rng.choices(DISCOUNT_RATES, DISCOUNT_WEIGHTS)[0]
                    row = {
                        "bill_id": f"B{bill_number:06d}",
                        "sale_date": day,
                        "store_id": store[0],
                        "product_id": product_id,
                        "quantity": quantity,
                        "unit_price": price,
                        "discount_amount": money(quantity * price * rate / 100),
                        "unit_cost": cost,
                    }
                    rows.append(row)
    return rows


def make_targets(rng, sales):
    """Create one target per store and month from the expected sales."""
    sales_by_year = Counter()
    bills_by_year = defaultdict(set)
    for row in sales:
        sales_by_year[row["sale_date"].year] += net_sales(row)
        bills_by_year[row["sale_date"].year].add(row["bill_id"])
    expected = Counter()
    for store in STORES:
        for day in all_dates():
            expected[(store[0], day.replace(day=1))] += expected_bills(store, day)
    rows = []
    for (store_id, month), bills in expected.items():
        average_bill = sales_by_year[month.year] / len(bills_by_year[month.year])
        if store_id in HARD_TARGET_STORES:
            factor = rng.uniform(*HARD_TARGET_RANGE)
        else:
            factor = rng.uniform(*NORMAL_TARGET_RANGE)
        amount = bills * float(average_bill) * factor
        row = {
            "store_id": store_id,
            "target_month": month,
            "sales_target": money(round(amount / 500) * 500),
        }
        rows.append(row)
    return rows


# ---------- Checks on the clean base data ----------

def check(name, passed):
    """Print the result and stop the script if a check fails."""
    if not passed:
        raise SystemExit(f"FAIL  {name}. No files were written.")
    print(f"PASS  {name}")


def check_base_data(sales, products, stores, targets):
    """Prove that the base data is clean before problems are added."""
    product_ids = {row["product_id"] for row in products}
    store_ids = {row["store_id"] for row in stores}
    sales_keys = {(row["bill_id"], row["product_id"]) for row in sales}
    target_keys = {(row["store_id"], row["target_month"]) for row in targets}
    months = {day.replace(day=1) for day in all_dates()}
    all_store_months = {(store_id, month) for store_id in store_ids for month in months}
    all_store_days = {(store_id, day) for store_id in store_ids for day in all_dates()}
    sales_months = {(row["store_id"], row["sale_date"].replace(day=1)) for row in sales}
    sales_days = {(row["store_id"], row["sale_date"]) for row in sales}
    bill_owner = {(row["bill_id"], row["store_id"], row["sale_date"]) for row in sales}
    bills = {row["bill_id"] for row in sales}
    lines_per_bill = Counter(row["bill_id"] for row in sales)

    check("20 stores, 100 products, 8 categories and 480 targets", (
        len(stores) == 20
        and len(products) == 100
        and len({row["category"] for row in products}) == 8
        and len(targets) == 480
    ))
    check("Number of sales lines is 60,000 to 70,000", 60000 <= len(sales) <= 70000)
    check("Number of bills is about 30,000", 28500 <= len(bills) <= 31500)
    check("Unique key: products", len(product_ids) == len(products))
    check("Unique key: stores", len(store_ids) == len(stores))
    check("Unique key: sales (bill_id + product_id)", len(sales_keys) == len(sales))
    check("Unique key: targets (store_id + target_month)", len(target_keys) == len(targets))
    check("Every product_id in sales exists", {row["product_id"] for row in sales} <= product_ids)
    check("Every store_id in sales exists", {row["store_id"] for row in sales} <= store_ids)
    check("Every store_id in targets exists", {row["store_id"] for row in targets} <= store_ids)
    check("Quantity, price and cost are above 0", all(
        row["quantity"] > 0 and row["unit_price"] > 0 and row["unit_cost"] > 0
        for row in sales
    ))
    check("Discount is between 0 and quantity * unit_price", all(
        0 <= row["discount_amount"] <= row["quantity"] * row["unit_price"]
        for row in sales
    ))
    check("Every bill has one store and one date", len(bill_owner) == len(bills))
    check("Every bill has 1 to 5 products", max(lines_per_bill.values()) <= 5)
    check("Every store has a target in all 24 months", target_keys == all_store_months)
    check("Every store has sales in all 24 months", sales_months == all_store_months)
    check("Every store has a bill on every day", sales_days == all_store_days)


# ---------- Totals of the clean base data ----------

def print_totals(sales, targets):
    """Print totals in the same format as verify_raw_data.py."""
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
    for name in ("Met", "Close", "Missed"):
        print(f"Status {name:<10} {status[name]}")


# ---------- Deliberate problems ----------

def to_text(rows):
    """Copy rows and turn every value into text for the CSV files."""
    return [{column: str(value) for column, value in row.items()} for row in rows]


def add_duplicates(rows, positions):
    """Return the rows with an exact copy after each chosen position."""
    result = []
    for position, row in enumerate(rows):
        result.append(row)
        if position in positions:
            result.append(dict(row))
    return result


def add_sales_problems(rng, sales):
    """Add the 7 sales problems. A bill never gets more than one."""
    rows = to_text(sales)
    lines_per_bill = Counter(row["bill_id"] for row in rows)
    candidates = [
        position for position, row in enumerate(rows)
        if lines_per_bill[row["bill_id"]] >= 2
    ]
    rng.shuffle(candidates)
    used_bills = set()

    def pick(count, is_suitable):
        """Choose rows from bills that have no problem yet."""
        chosen = []
        for position in candidates:
            if len(chosen) == count:
                break
            bill_id = rows[position]["bill_id"]
            if bill_id not in used_bills and is_suitable(sales[position]):
                chosen.append(position)
                used_bills.add(bill_id)
        if len(chosen) != count:
            raise SystemExit("Not enough suitable rows for a problem.")
        return chosen

    def any_row(row):
        """Every row is suitable."""
        return True

    def has_no_discount(row):
        """Only a real discount of 0 may become blank."""
        return row["discount_amount"] == 0

    def needs_separator(row):
        """A price of 1,000 or more shows a thousands separator."""
        return row["unit_price"] >= 1000

    for position in pick(SALES_TEXT_PRICES, needs_separator):
        price = sales[position]["unit_price"]
        rows[position]["unit_price"] = "\u20b9" + add_commas(price)

    for position in pick(SALES_BLANK_DISCOUNTS, has_no_discount):
        rows[position]["discount_amount"] = ""

    for position in pick(SALES_OTHER_DATE_FORMAT, any_row):
        rows[position]["sale_date"] = sales[position]["sale_date"].strftime("%d-%m-%Y")

    for number, position in enumerate(pick(SALES_BAD_PRODUCT_IDS, any_row)):
        product_id = rows[position]["product_id"]
        versions = [product_id.lower(), " " + product_id, product_id + "  "]
        rows[position]["product_id"] = versions[number % 3]

    for position in pick(SALES_NEGATIVE_QUANTITIES, any_row):
        rows[position]["quantity"] = "-" + rows[position]["quantity"]

    rejected = pick(SALES_UNKNOWN_STORES, any_row)
    for number, position in enumerate(rejected):
        rows[position]["store_id"] = ["S91", "S95", "S99"][number % 3]

    duplicates = set(pick(SALES_DUPLICATES, any_row))
    return add_duplicates(rows, duplicates), [sales[position] for position in rejected]


def add_product_problems(rng, products):
    """Add the 3 product problems, each on a different row."""
    rows = to_text(products)
    bad_names = {
        "Electronics": "electronics",
        "Grocery": "Groceries",
        "Clothing": "CLOTHING",
        "Footwear": "Foot wear",
        "Home & Kitchen": "Home and Kitchen",
        "Beauty & Care": "beauty & care",
    }
    used = set()
    for category in list(bad_names)[:PRODUCT_BAD_CATEGORIES]:
        positions = [p for p, row in enumerate(rows) if row["category"] == category]
        position = rng.choice(positions)
        rows[position]["category"] = bad_names[category]
        used.add(position)
    free = [position for position in range(len(rows)) if position not in used]
    chosen = rng.sample(free, PRODUCT_NAME_SPACES + PRODUCT_DUPLICATES)
    for number, position in enumerate(chosen[:PRODUCT_NAME_SPACES]):
        name = rows[position]["product_name"]
        versions = ["  " + name, name + " "]
        rows[position]["product_name"] = versions[number % 2]
    return add_duplicates(rows, set(chosen[PRODUCT_NAME_SPACES:]))


def add_store_problems(stores):
    """Add the 2 store problems, each on a different row."""
    rows = to_text(stores)
    old_cities = {"S07": "Bangalore", "S17": "Bombay"}
    bad_regions = {"S03": "north", "S14": "EAST"}
    for row in rows:
        row["city"] = old_cities.get(row["store_id"], row["city"])
        row["region"] = bad_regions.get(row["store_id"], row["region"])
    if len(old_cities) != STORE_OLD_CITIES or len(bad_regions) != STORE_BAD_REGIONS:
        raise SystemExit("The store problems do not match their constants.")
    return rows


def add_target_problems(rng, targets):
    """Add the 3 target problems, each on a different row."""
    rows = to_text(targets)
    total = TARGET_OTHER_MONTH_FORMAT + TARGET_TEXT_AMOUNTS + TARGET_DUPLICATES
    chosen = rng.sample(range(len(rows)), total)
    month_rows = chosen[:TARGET_OTHER_MONTH_FORMAT]
    amount_rows = chosen[TARGET_OTHER_MONTH_FORMAT:-TARGET_DUPLICATES]
    duplicate_rows = chosen[-TARGET_DUPLICATES:]
    # Month names are written here so that the computer language has no effect.
    names = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    for position in month_rows:
        month = targets[position]["target_month"]
        rows[position]["target_month"] = f"{names[month.month - 1]}-{month.year}"
    for position in amount_rows:
        rows[position]["sales_target"] = add_commas(targets[position]["sales_target"])
    return add_duplicates(rows, set(duplicate_rows))


# ---------- Write the files ----------

def write_csv(file_name, columns, rows):
    """Write one CSV file as UTF-8 with BOM and simple line endings."""
    path = RAW_FOLDER / file_name
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{file_name:<14} {len(rows)} rows")


def main():
    """Create the clean data, check it, add the problems and save the files."""
    rng = random.Random(SEED)
    stores = make_stores()
    products, prices, weights = make_products(rng)
    sales = make_sales(rng, products, prices, weights)
    targets = make_targets(rng, sales)

    print("CHECKS ON THE CLEAN BASE DATA")
    check_base_data(sales, products, stores, targets)

    raw_sales, rejected = add_sales_problems(rng, sales)
    raw_products = add_product_problems(rng, products)
    raw_stores = add_store_problems(stores)
    raw_targets = add_target_problems(rng, targets)

    print("\nCLEAN BASE TOTALS")
    print_totals(sales, targets)
    print(f"\nNet sales of the {len(rejected)} rows that get an unknown store_id")
    print(f"Rejected value    {sum(net_sales(row) for row in rejected)}")

    print("\nFILES WRITTEN TO data/raw")
    RAW_FOLDER.mkdir(parents=True, exist_ok=True)
    write_csv("sales.csv", SALES_COLUMNS, raw_sales)
    write_csv("products.csv", PRODUCT_COLUMNS, raw_products)
    write_csv("stores.csv", STORE_COLUMNS, raw_stores)
    write_csv("targets.csv", TARGET_COLUMNS, raw_targets)


if __name__ == "__main__":
    main()
