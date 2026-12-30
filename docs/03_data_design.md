# Retail Sales Dashboard: Data Design

> **The data is synthetic.** The company, stores, products, sales and targets are made up by `scripts/generate_data.py`. They do not describe any real business or market.

## 1. The four files

| File | One row represents | Unique key | Links to |
|---|---|---|---|
| sales.csv | One product on one store bill | bill_id + product_id | products by product_id, stores by store_id |
| products.csv | One product | product_id | - |
| stores.csv | One store | store_id | - |
| targets.csv | The sales target of one store for one month | store_id + target_month | stores by store_id |

The unique keys are true after cleaning. The raw files contain duplicates on purpose.

```mermaid
erDiagram
    STORES ||--o{ SALES : "store_id"
    PRODUCTS ||--o{ SALES : "product_id"
    STORES ||--o{ TARGETS : "store_id"
    SALES {
        text bill_id
        date sale_date
        text store_id
        text product_id
        int quantity
        decimal unit_price
        decimal discount_amount
        decimal unit_cost
    }
    PRODUCTS {
        text product_id
        text product_name
        text category
    }
    STORES {
        text store_id
        text store_name
        text region
        text state
        text city
        text store_type
    }
    TARGETS {
        text store_id
        date target_month
        decimal sales_target
    }
```

### Fact and dimension tables

- **sales is a fact table.** It records events and holds numbers that we add up, such as quantity and discount.
- **targets is a second fact table.** It also holds a number that we add up, but at a different level of detail: one row per store per month, with no day and no product. Joining it directly to sales would repeat each target on many sales rows and make it far too large.
- **products and stores are dimension tables.** They describe the sales. We use their columns to filter and group, for example by category or region.

## 2. Data dictionary

### sales.csv

| Column | Type after cleaning | Meaning | Example |
|---|---|---|---|
| bill_id | Text | Bill number, unique across all stores. One bill belongs to one store and one date. | B000002 |
| sale_date | Date | Date of the bill | 2024-01-01 |
| store_id | Text | Store that made the sale | S01 |
| product_id | Text | Product sold | P039 |
| quantity | Whole number | Units sold on the line | 2 |
| unit_price | Decimal number | Price of one unit in INR, before discount and without GST | 399.00 |
| discount_amount | Decimal number | Total INR discount for the whole line, not for one unit | 199.50 |
| unit_cost | Decimal number | Cost of one unit in INR at the time of sale | 218.92 |

### products.csv

| Column | Type after cleaning | Meaning | Example |
|---|---|---|---|
| product_id | Text | Unique product ID | P001 |
| product_name | Text | Generic product name, with no real brand | Bluetooth Speaker |
| category | Text | One of 8 product groups | Electronics |

### stores.csv

| Column | Type after cleaning | Meaning | Example |
|---|---|---|---|
| store_id | Text | Unique store ID | S01 |
| store_name | Text | Made-up store name | Delhi Riverside |
| region | Text | North, South, East or West | North |
| state | Text | State or union territory of the store | Delhi |
| city | Text | City of the store | Delhi |
| store_type | Text | Flagship, Standard or Express | Flagship |

### targets.csv

| Column | Type after cleaning | Meaning | Example |
|---|---|---|---|
| store_id | Text | Store that has the target | S01 |
| target_month | Date | First day of the target month | 2024-01-01 |
| sales_target | Decimal number | Net sales target for the month in INR | 204500.00 |

## 3. Size of the data

- Period: 1 January 2024 to 31 December 2025, which is 731 days
- 20 stores in 12 cities, and 100 products in 8 categories
- 30,388 bills and 66,246 sales lines before problems are added, with 1 to 5 different products per bill
- Every store has at least 1 bill on every day
- 480 targets: 20 stores x 24 months

**The number of bills is a small sample.** Each store has about 2 bills per day on average, which is much lower than in a real store. This keeps the files small, but random ups and downs are larger than they would be in real data, especially for one store in one month.

## 4. Patterns built in on purpose

These patterns come from settings in the script. **They are not discoveries**, and the report must not present them as real market findings.

| No. | Pattern | Setting in the script |
|---|---|---|
| 1 | Higher sales in October and November | Bills x 1.45 in October and x 1.40 in November. Other months are 0.92 to 1.10. |
| 2 | Higher sales on weekends | Bills x 1.35 on Saturday and Sunday, x 0.90 on other days |
| 3 | Store type sets the size | Average bills per day before other effects: Flagship 3.40, Standard 1.72, Express 1.20. Each store also has a small size factor from 0.92 to 1.08. |
| 4 | Growth in 2025 | Bills x 1.10 in 16 stores |
| 5 | Four declining stores in 2025 | Bills x 0.80 in S04, x 0.78 in S09, x 0.80 in S13 and x 0.76 in S18 |
| 6 | Price changes on 1 January 2025 | Each price rises by about 2% to 6%. The cost share of the price also moves by -0.5% to +1.5%. |
| 7 | Two categories with high sales and low margin | Electronics and Grocery: cost is 80% to 87% of the price. In the other categories it is 48% to 65%. |
| 8 | Four products with very low or slightly negative profit | Power Bank, USB Cable, Cooking Oil 1 L and Water Bottle: cost is 92.5% to 95% of the 2024 price, so an average discount can remove the profit |
| 9 | Discounts from 0% to 25% | 0% on about 50% of lines, 5% on 10%, 10% on 14%, 15% on 12%, 20% on 8% and 25% on 6% |
| 10 | Discounts do not change demand | The discount is chosen at random. It has no effect on quantity, store, product or season, so this data cannot show whether discounts increase sales. |
| 11 | Popularity differs by product | Each category has a weight, highest for Grocery, and each product has a random factor from 0.6 to 1.4 |
| 12 | Grocery lines have more units | 1 to 5 units per line. Other categories have 1 to 3. |
| 13 | Targets follow expected sales | Expected bills of the store and month x the average bill value of the year x a random factor from 0.88 to 1.06 |
| 14 | Three stores often miss their target | S06, S11 and S16 use a target factor from 1.10 to 1.25 |

A minimum of 1 bill per store per day makes low-season and weekday effects slightly weaker in Express stores.

## 5. Deliberate problems and fixes

The cleaning is done in Power Query. See [04_power_query_cleaning.md](04_power_query_cleaning.md).

| No. | File | Column | Problem | Exact count | Fix |
|---|---|---|---|---|---|
| 1 | sales.csv | All | Exact duplicate rows | 150 | Keep one copy |
| 2 | sales.csv | discount_amount | Blank value | 200 | Use 0, because no discount was recorded. **Assumption.** |
| 3 | sales.csv | sale_date | DD-MM-YYYY format. The others use YYYY-MM-DD. | 2,000 | Convert both to one date type |
| 4 | sales.csv | product_id | Extra spaces or lower-case letters | 100 | Trim and make upper case |
| 5 | sales.csv | quantity | Negative sign | 50 | Make it positive, because the business has no returns. **Assumption.** |
| 6 | sales.csv | unit_price | Text with a rupee sign and separators, such as ₹1,299.00 | 150 | Remove the rupee sign and commas, then convert |
| 7 | sales.csv | store_id | Store does not exist in stores.csv (S91, S95, S99) | 40 | Remove from sales, keep in a separate rejected query and report the value |
| 8 | products.csv | category | Different spelling or letter case | 6 | Standardise |
| 9 | products.csv | product_name | Extra spaces at the start or end | 5 | Trim |
| 10 | products.csv | All | Exact duplicate rows | 2 | Keep one copy |
| 11 | stores.csv | city | Old city name | 2 | Bangalore to Bengaluru, Bombay to Mumbai |
| 12 | stores.csv | region | Wrong letter case (north, EAST) | 2 | North, East |
| 13 | targets.csv | target_month | Format like Jan-2024. The others use YYYY-MM-DD. | 48 | Convert to a date, the first day of the month |
| 14 | targets.csv | sales_target | Thousands separators, such as 1,46,000.00 | 20 | Remove the commas and convert to a number |
| 15 | targets.csv | All | Exact duplicate rows | 4 | Keep one copy |

**Category fixes:** electronics to Electronics, Groceries to Grocery, CLOTHING to Clothing, Foot wear to Footwear, Home and Kitchen to Home & Kitchen, beauty & care to Beauty & Care.

**Rules used when adding the problems**

- No row has two problems. In sales, no bill has two problem rows.
- Duplicates are copies of otherwise clean rows.
- Problem rows in sales come only from bills with 2 or more lines, so a rejected row never removes a whole bill.
- Blank discounts are used only where the real discount was 0.

**File format:** UTF-8 with BOM, comma separated, one header row, quotes only where needed, `\n` line endings and an empty field for a missing value. The BOM helps Excel show the rupee sign correctly.

## 6. Row counts

| File | Base rows | Duplicates | Raw rows | Rejected | Rows after cleaning |
|---|---|---|---|---|---|
| sales.csv | 66,246 | 150 | 66,396 | 40 | 66,206 |
| products.csv | 100 | 2 | 102 | 0 | 100 |
| stores.csv | 20 | 0 | 20 | 0 | 20 |
| targets.csv | 480 | 4 | 484 | 0 | 480 |

## 7. Reference totals

`scripts/verify_raw_data.py` calculates these from the CSV files after the fixes. The "After cleaning" column was used to check Power Query and DAX. Amounts are in INR.

| Total | After cleaning | 40 rejected rows | Clean base data |
|---|---|---|---|
| Sales rows | 66,206 | 40 | 66,246 |
| Net Sales | 60828227.05 | 33171.20 | 60861398.25 |
| Total Cost | 43180135.93 | 24340.97 | 43204476.90 |
| Gross Profit | 17648091.12 | 8830.23 | 17656921.35 |
| Profit Margin % | 29.0130 | - | 29.0117 |
| Total Bills | 30,388 | 0 bills lost | 30,388 |
| Units Sold | 107,618 | 62 | 107,680 |
| Total Discount | 4413594.95 | 2385.80 | 4415980.75 |
| Sales Target | 61012500.00 | - | 61012500.00 |
| Net Sales 2024 | 29455764.55 | 14065.45 | 29469830.00 |
| Net Sales 2025 | 31372462.50 | 19105.75 | 31391568.25 |

| Target status (480 store-months) | After cleaning | Clean base data |
|---|---|---|
| Met | 247 | 248 |
| Close | 131 | 130 |
| Missed | 102 | 102 |

One store-month moves from Met to Close: S07 in March 2024. A rejected row lowers its sales from 98975.60 to 98406.55, and its target is 98500.00. So rejected rows can change a result, and their value must be shown to the reader.

The status uses the rule from the project definition: Met is 100% or more, Close is 90% to below 100%, and Missed is below 90%, on exact values.

Money is calculated with Python's `Decimal` type, because `float` cannot store many decimal amounts exactly and can add small rounding errors.

## 8. How to run the scripts

You need Python 3. No extra packages are needed. Run both commands from the project folder:

```text
python scripts/generate_data.py
python scripts/verify_raw_data.py
```

1. `generate_data.py` creates the clean data, checks it, adds the problems and **overwrites** the 4 files in `data/raw/`. The seed and dates are fixed, so every run gives identical files. If a check fails, it stops and writes nothing.
2. `verify_raw_data.py` only reads the 4 files. It compares the row counts, the 15 problems and the totals with the approved values, and prints PASS or FAIL for each check. If a check fails, the script ends with an error code. At the end it prints the reference totals.

To compare the two scripts, check that "CLEAN BASE TOTALS" from the first script equals "CLEANED ROWS PLUS REJECTED ROWS" from the second.

Do not open and save the CSV files in Excel, because Excel can change the date and number formats.
