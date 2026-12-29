# Retail Sales Dashboard: Cleaning the Data in Power Query

> **Status: done.** The queries were run in Power BI Desktop, and all 47 checks passed. See section 6.

## 1. How the data flows

```mermaid
flowchart LR
    P[pDataFolder] --> R
    F[4 CSV files] --> R[Raw queries<br/>all columns as text]
    R --> SC[Sales_Clean]
    R --> C[Products, Stores, Targets]
    SC --> S[Sales]
    SC --> X[Sales_Rejected]
    C -->|known stores| S
    C -->|known stores| X
    C --> M[(Model: 4 tables)]
    S --> M
    R --> D[Data_Check]
    C --> D
    S --> D
    X --> D
```

The code of every query is in the `powerquery/` folder, one `.pq` file per query with the same name.

## 2. Queries

| Group | Query | Purpose | Loaded to the model |
|---|---|---|---|
| Parameters | pDataFolder | Folder path of the CSV files | No |
| Raw | Sales_Raw, Products_Raw, Stores_Raw, Targets_Raw | The CSV files exactly as they are | No |
| Clean | Products, Stores, Targets | Cleaned tables | Yes |
| Clean | Sales_Clean | All cleaned sales rows, including unknown stores | No |
| Clean | Sales | Cleaned sales rows with a known store | Yes |
| Clean | Sales_Rejected | Cleaned sales rows with an unknown store | No |
| Checks | Data_Check | 47 PASS or FAIL checks | No |

### Design choices

- **Parameter for the folder.** The path is written in one place. If the folder moves, one value changes and not four queries.
- **Raw queries are never changed.** They are the evidence of the original data. We can always compare the cleaned data with them.
- **No automatic types.** Power BI looks at a sample of rows and guesses. With the English (India) locale it could guess dates or prices from the first rows, and later rows in another format would become errors or be read wrongly. It could also turn a price with a rupee sign into a number, so the problem would be hidden and could not be counted.
- **Fixed decimal number for money.** It stores exactly 4 decimal places. The Decimal number type is a floating-point type, so adding many amounts can give tiny differences, such as 0.0000001.
- **No Remove Errors or Replace Errors.** They would hide a new problem. An unexpected value must stay visible as an error.
- **Run Data_Check after every refresh of changed data.** Errors are visible in Power Query, but Power BI can load an error cell as a blank value. The checks would show the problem.
- **Products was built by clicking** in the Power Query Editor. The category formula was pasted into the Custom Column window. The other queries were pasted into the Advanced Editor.

## 3. Problems and fixes

"Rows expected" comes from [03_data_design.md](03_data_design.md). "Rows found" comes from the Data_Check result.

| No. | Problem | Query and step | Rule | Rows expected | Rows found | Result for the rows |
|---|---|---|---|---|---|---|
| 1 | Exact duplicate sales rows | Sales_Clean: RemovedDuplicates | Keep one copy, comparing all raw columns | 150 | 150 | Removed |
| 2 | Blank discount | Sales_Clean: FilledDiscount | Empty text or null becomes 0 (assumption) | 200 | 200 | Fixed |
| 3 | DD-MM-YYYY dates | Sales_Clean: ConvertedDate | Format chosen by the position of the first dash | 2,000 | 2,000 | Fixed |
| 4 | Untidy product_id | Sales_Clean: FixedProductId | Trim and upper case | 100 | 100 | Fixed |
| 5 | Negative quantity | Sales_Clean: FixedQuantity | Remove the minus sign (assumption) | 50 | 50 | Fixed |
| 6 | Price as text | Sales_Clean: CleanedPrice, then SetTypes | Remove the rupee sign and commas, then convert | 150 | 150 | Fixed |
| 7 | Unknown store_id | Sales: MatchedStores, and Sales_Rejected: UnmatchedStores | Compare with the Stores query | 40 | 40 | Rejected |
| 8 | Category spelling | Products: AddedCleanCategory | Look up in a mapping table | 6 | 6 | Fixed |
| 9 | Spaces in product_name | Products: TrimmedName | Trim | 5 | 5 | Fixed |
| 10 | Exact duplicate products | Products: RemovedDuplicates | Keep one copy | 2 | 2 | Removed |
| 11 | Old city names | Stores: FixedCity | Look up in a mapping table | 2 | 2 | Fixed |
| 12 | Region letter case | Stores: FixedRegion | First letter upper case | 2 | 2 | Fixed |
| 13 | Month like Jan-2024 | Targets: ConvertedMonth | Format chosen by the text pattern, culture en-US | 48 | 48 | Fixed |
| 14 | Thousands separators | Targets: RemovedCommas, then SetTypes | Remove commas, then convert | 20 | 20 | Fixed |
| 15 | Exact duplicate targets | Targets: RemovedDuplicates | Keep one copy | 4 | 4 | Removed |

A category, city or date pattern that we did not plan for gives an error. It does not pass silently.

## 4. The sales steps in simple words

| Query and step | What it does | Similar SQL |
|---|---|---|
| Sales_Raw: Source | Reads the CSV file as text | `LOAD DATA INFILE` |
| Sales_Raw: PromotedHeaders | Uses the first row as column names | `IGNORE 1 LINES`, with the names taken from that line |
| Sales_Clean: ParseDate | Defines a small function, used later in ConvertedDate | `CREATE FUNCTION` |
| Sales_Clean: RemovedDuplicates | Keeps one copy of identical rows | `SELECT DISTINCT *` |
| Sales_Clean: FixedProductId | Removes outer spaces and uses upper case | `UPPER(TRIM(product_id))` |
| Sales_Clean: FilledDiscount | Replaces a blank with 0 | `COALESCE(NULLIF(discount_amount, ''), 0)` |
| Sales_Clean: ConvertedDate | Reads the date with the matching format | `CASE WHEN ... THEN STR_TO_DATE(...) END` |
| Sales_Clean: CleanedPrice | Removes the rupee sign and commas | `REPLACE(REPLACE(unit_price, '₹', ''), ',', '')` |
| Sales_Clean: FixedQuantity | Removes the minus sign | `ABS(quantity)` |
| Sales_Clean: SetTypes | Sets the final data types | `CAST(... AS DECIMAL(19,4))` |
| Sales: MatchedStores | Keeps rows with a known store | `INNER JOIN stores` |
| Sales_Rejected: UnmatchedStores | Keeps rows without a known store | `LEFT JOIN stores ... WHERE stores.store_id IS NULL` |
| Both: RemovedMatchColumn | Removes the helper column | Leaving a column out of `SELECT` |

## 5. Column types of the loaded tables

| Table | Columns |
|---|---|
| Sales | bill_id Text, sale_date Date, store_id Text, product_id Text, quantity Whole number, unit_price, discount_amount and unit_cost Fixed decimal number |
| Products | product_id Text, product_name Text, category Text |
| Stores | store_id, store_name, region, state, city, store_type: all Text |
| Targets | store_id Text, target_month Date, sales_target Fixed decimal number |

## 6. Check results

All **47 of 47 checks passed** when the queries were run in Power BI Desktop on 29 December 2026.

| No. | Check | Expected | Actual | Result |
|---|---|---|---|---|
| 1.01 | Raw sales: exact duplicates | 150 | 150 | PASS |
| 1.02 | Raw sales: blank discount | 200 | 200 | PASS |
| 1.03 | Raw sales: DD-MM-YYYY dates | 2000 | 2000 | PASS |
| 1.04 | Raw sales: untidy product_id | 100 | 100 | PASS |
| 1.05 | Raw sales: negative quantity | 50 | 50 | PASS |
| 1.06 | Raw sales: price as text | 150 | 150 | PASS |
| 1.07 | Raw sales: unknown store_id | 40 | 40 | PASS |
| 1.08 | Raw products: category spelling | 6 | 6 | PASS |
| 1.09 | Raw products: spaces in name | 5 | 5 | PASS |
| 1.10 | Raw products: exact duplicates | 2 | 2 | PASS |
| 1.11 | Raw stores: old city name | 2 | 2 | PASS |
| 1.12 | Raw stores: region letter case | 2 | 2 | PASS |
| 1.13 | Raw targets: month like Jan-2024 | 48 | 48 | PASS |
| 1.14 | Raw targets: thousands separators | 20 | 20 | PASS |
| 1.15 | Raw targets: exact duplicates | 4 | 4 | PASS |
| 2.1 | Raw rows: sales | 66396 | 66396 | PASS |
| 2.2 | Raw rows: products | 102 | 102 | PASS |
| 2.3 | Raw rows: stores | 20 | 20 | PASS |
| 2.4 | Raw rows: targets | 484 | 484 | PASS |
| 3.1 | Clean rows: Sales | 66206 | 66206 | PASS |
| 3.2 | Clean rows: Sales_Rejected | 40 | 40 | PASS |
| 3.3 | Clean rows: Products | 100 | 100 | PASS |
| 3.4 | Clean rows: Stores | 20 | 20 | PASS |
| 3.5 | Clean rows: Targets | 480 | 480 | PASS |
| 4 | Net Sales | 60828227.05 | 60828227.05 | PASS |
| 5 | Total Cost | 43180135.93 | 43180135.93 | PASS |
| 6 | Gross Profit | 17648091.12 | 17648091.12 | PASS |
| 7 | Units Sold | 107618 | 107618 | PASS |
| 8 | Total Discount | 4413594.95 | 4413594.95 | PASS |
| 9 | Total Bills | 30388 | 30388 | PASS |
| 10 | Sales Target | 61012500.00 | 61012500.00 | PASS |
| 11.1 | Net Sales 2024 | 29455764.55 | 29455764.55 | PASS |
| 11.2 | Net Sales 2025 | 31372462.50 | 31372462.50 | PASS |
| 12 | Net Sales of Sales_Rejected | 33171.20 | 33171.20 | PASS |
| 13.1 | Sales: repeated bill_id + product_id | 0 | 0 | PASS |
| 13.2 | Targets: repeated store_id + target_month | 0 | 0 | PASS |
| 14.1 | Sales: product_id not in Products | 0 | 0 | PASS |
| 14.2 | Targets: store_id not in Stores | 0 | 0 | PASS |
| 15.1 | First sale date | 2024-01-01 | 2024-01-01 | PASS |
| 15.2 | Last sale date | 2025-12-31 | 2025-12-31 | PASS |
| 16.1 | Sales: empty cells | 0 | 0 | PASS |
| 16.2 | Products: empty cells | 0 | 0 | PASS |
| 16.3 | Stores: empty cells | 0 | 0 | PASS |
| 16.4 | Targets: empty cells | 0 | 0 | PASS |
| 17.1 | Number of categories | 8 | 8 | PASS |
| 17.2 | Number of regions | 4 | 4 | PASS |
| 17.3 | Number of cities | 12 | 12 | PASS |

Other checks after loading on 30 December 2026:

| Check | Result |
|---|---|
| Column quality of the 4 loaded tables | 100% valid, 0% error and 0% empty in all 20 columns, for all rows |
| Rows in Table view | Sales 66,206, Products 100, Stores 20, Targets 480 |
| Model view | 4 tables and no relationships |
| Code in the .pbix compared with the `.pq` files | The same code in all 12 queries. Only spaces and comments differ in Products and pDataFolder. |

The checks use exact comparison. Data_Check adds money with decimal precision, because the normal precision in Power Query is floating point and could show a tiny difference that is not a real error.

## 7. Assumptions and rejected rows

1. **Blank discount means 0.** We assume that no discount was given when none was recorded.
2. **A negative quantity is a sign mistake.** The business has no returns, so -2 means 2.

**Rejected rows:** 40 sales rows have a store_id that does not exist in Stores. Their net sales value is INR 33,171.20. They are not deleted. They stay visible in Sales_Rejected, but they are not in the report totals.

## 8. Using the project on another computer

1. Open the .pbix file and choose **Home > Transform data**.
2. Select **pDataFolder** in the Queries pane.
3. Type the path of the `data\raw` folder on that computer. The path must end with a backslash.
4. Choose **Home > Close & Apply**.

## 9. Troubleshooting

| Problem | Cause | What to do |
|---|---|---|
| File not found (DataSource.Error) | The path in pDataFolder is wrong, or the last backslash is missing | Correct the parameter. Check that the folder holds the 4 CSV files. |
| Date conversion error | A date has a format that was not planned, or a step was changed | Click the white space next to the word Error to read the message. Find the row in the Raw query. Do not use Remove Errors. |
| Message about privacy levels | Power BI asks before it combines data sources | All sources here are local files of one project. Choose **Organizational** for each one and save. |
| Wrong characters instead of the rupee sign | The file was read with another encoding | Check that the Raw query has `Encoding = 65001`. |
| The key didn't match any rows | A category or city is not in the mapping table | Check the raw value. Add it to the mapping table only if you are sure what it means. |
