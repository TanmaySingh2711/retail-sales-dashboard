# Retail Sales Dashboard: Data Model

> **Status: built and checked in Power BI Desktop.** All 8 checks match the Python reference exactly (section 8).

## 1. The model

```mermaid
erDiagram
    PRODUCTS ||--o{ SALES : "product_id"
    STORES ||--o{ SALES : "store_id"
    DATE ||--o{ SALES : "Date to sale_date"
    STORES ||--o{ TARGETS : "store_id"
    DATE ||--o{ TARGETS : "Date to target_month"
```

![Model view in Power BI](../images/data_model.png)

This is a star-style model. A star schema has one fact table in the middle and dimension tables around it. Here, two fact tables share dimensions. This is sometimes called a **galaxy or constellation schema**, made of two stars.

## 2. Tables

| Table | Fact or dimension | One row represents | Rows |
|---|---|---|---|
| Sales | Fact | One product on one bill | 66,206 |
| Targets | Fact | The sales target of one store for one month | 480 |
| Products | Dimension | One product | 100 |
| Stores | Dimension | One store | 20 |
| Date | Dimension | One day | 731 |

## 3. Relationships

| One side | Many side | Type | Filter direction | Active |
|---|---|---|---|---|
| Products[product_id] | Sales[product_id] | One-to-many | Single | Yes |
| Stores[store_id] | Sales[store_id] | One-to-many | Single | Yes |
| 'Date'[Date] | Sales[sale_date] | One-to-many | Single | Yes |
| Stores[store_id] | Targets[store_id] | One-to-many | Single | Yes |
| 'Date'[Date] | Targets[target_month] | One-to-many | Single | Yes |

- **How a filter flows.** A filter moves from the one side to the many side. If we select North in Stores, Sales and Targets keep only the rows of the North stores.
- **Why not Both.** With two-way filters, a filter could also travel from Sales back to a dimension and then into Targets. The results become hard to predict, and there can be more than one path between tables.
- **Why Sales and Targets are not connected.** Each store has many rows in both tables, so a direct link would be many-to-many and could give wrong totals. They meet through Stores and Date.
- **Products has no link to Targets.** A target is set for a whole store, so it cannot be split by product. The measures in Objective 6 will show a blank target when a product or category is selected.
- **Targets use the first day of the month.** A filter on 15 March finds no target row, because the target is stored on 1 March. The measures in Objective 6 will show targets for full months only.

### Relationship compared with a SQL JOIN

| | Relationship in Power BI | JOIN in SQL |
|---|---|---|
| Same | Connects tables with a key | Connects tables with a key |
| When it is written | Once, in the model | In every query |
| Result | Tables stay separate, and filters travel between them | One combined result set |
| Two fact tables | Each one is added up separately, so totals stay correct | Joining them directly repeats rows |
| Missing key | Rows appear under a blank item | Depends on INNER or LEFT JOIN |

## 4. Date table

The code is in `dax/date_table.dax`.

| Column | Example | Sorted by |
|---|---|---|
| Date | 01-Jan-2024 | - |
| Year | 2024 | - |
| Quarter | Q1 | - |
| Month Number (hidden) | 1 | - |
| Month | Jan | Month Number |
| Year Month Key (hidden) | 202401 | - |
| Year Month | Jan 2024 | Year Month Key |
| Day Number (hidden) | 1 = Monday | - |
| Day Name | Mon | Day Number |
| Day Type | Weekday or Weekend | - |

- **Fixed dates.** The project covers exactly 2024 and 2025. Fixed dates guarantee full years, even if a data file starts late or ends early. If 2026 data is added, the end date must be changed.
- **Full years with no missing days.** Time calculations, such as same period last year, move dates back and forth. A missing day would give a wrong or blank result.
- **Sort settings.** Without them, text is sorted by alphabet: Apr, Aug, Dec, Feb.
- **Marked as date table.** This tells Power BI which column holds the unique, complete dates for time calculations.

## 5. Calculated columns

The code is in `dax/calculated_columns.dax`. Both columns are in Sales.

| Column | Values | Sorted by |
|---|---|---|
| Discount Level | No discount, Up to 10%, Above 10% to 20%, Above 20% | Discount Level Order |
| Discount Level Order (hidden) | 1 to 4 | - |

- **Why a calculated column and not a measure.** Question 11 needs the discount level on a chart axis. A column gives every row a fixed label that can be used on an axis. A measure gives only a calculated result.
- **Why the order column does not use Discount Level.** Discount Level is sorted by the order column. If the order column also needed Discount Level, each would wait for the other. This is a circular dependency error.

## 6. Names, hidden columns and formats

| Table | Renamed in the model |
|---|---|
| Products | product_name to Product, category to Category |
| Stores | store_name to Store, region to Region, state to State, city to City, store_type to Store Type |

| Table | Visible | Hidden |
|---|---|---|
| Sales | Discount Level | bill_id, sale_date, store_id, product_id, quantity, unit_price, discount_amount, unit_cost, Discount Level Order |
| Targets | None | store_id, target_month, sales_target |
| Products | Product, Category | product_id |
| Stores | Store, Region, State, City, Store Type | store_id |
| Date | Date, Year, Quarter, Month, Year Month, Day Name, Day Type | Month Number, Year Month Key, Day Number |

- **Effect on Power Query.** Power BI saved these new names as a "Renamed Columns" step at the end of the Products and Stores queries. The Data_Check query was updated to use the new names, and all 47 checks pass again. The cleaning rules did not change.
- Hidden columns still work in DAX. They are only removed from the field list.
- Report users should use measures and not raw columns. For example, adding up unit_price gives a number without a meaning.
- Targets has no visible columns until measures are added in Objective 6.
- All number columns are set to "Don't summarize", dates use `dd-MMM-yyyy`, and money has 2 decimals.

## 7. Hierarchies

| Table | Hierarchy | Levels |
|---|---|---|
| Stores | Location | Region > State > City > Store |
| Date | Calendar | Year > Quarter > Month |

## 8. Check results

`dax/model_checks.dax` was run in Power BI Desktop on 30 December 2026. All 55 result rows (90 numbers) were compared by script with `scripts/reference_totals.py`. **Differences: 0.** Each number below is both the DAX result and the Python result.

**Check 1: Row counts**

| Item | Count |
|---|---:|
| Rows: Sales | 66,206 |
| Rows: Targets | 480 |
| Rows: Products | 100 |
| Rows: Stores | 20 |
| Rows: Date | 731 |
| Date: different dates | 731 |
| Date: days from first to last | 731 |

**Check 2: Region**

| Item | Net Sales | Sales Target |
|---|---:|---:|
| East | 8,998,102.70 | 8,893,500.00 |
| North | 16,206,938.85 | 15,775,500.00 |
| South | 20,086,503.75 | 21,040,500.00 |
| West | 15,536,681.75 | 15,303,000.00 |

**Check 3: Category**

| Item | Net Sales |
|---|---:|
| Beauty & Care | 3,171,127.95 |
| Clothing | 9,415,569.65 |
| Electronics | 10,402,629.00 |
| Footwear | 9,121,209.00 |
| Grocery | 11,242,600.00 |
| Home & Kitchen | 7,454,616.80 |
| Sports & Fitness | 5,209,097.05 |
| Stationery & Toys | 4,811,377.60 |

**Check 4: Month**

| Item | Net Sales | Sales Target |
|---|---:|---:|
| Jan 2024 | 2,270,945.15 | 2,260,500.00 |
| Feb 2024 | 2,081,999.40 | 2,030,000.00 |
| Mar 2024 | 2,335,551.90 | 2,271,000.00 |
| Apr 2024 | 2,156,451.50 | 2,124,000.00 |
| May 2024 | 2,447,918.10 | 2,399,500.00 |
| Jun 2024 | 2,227,083.90 | 2,164,500.00 |
| Jul 2024 | 2,142,646.65 | 2,165,500.00 |
| Aug 2024 | 2,370,505.05 | 2,317,500.00 |
| Sep 2024 | 2,331,307.70 | 2,325,500.00 |
| Oct 2024 | 3,334,978.30 | 3,405,000.00 |
| Nov 2024 | 3,228,471.95 | 3,146,000.00 |
| Dec 2024 | 2,527,904.95 | 2,680,000.00 |
| Jan 2025 | 2,408,329.05 | 2,398,000.00 |
| Feb 2025 | 2,222,063.60 | 2,142,500.00 |
| Mar 2025 | 2,379,709.15 | 2,479,500.00 |
| Apr 2025 | 2,237,620.45 | 2,310,500.00 |
| May 2025 | 2,589,761.85 | 2,575,500.00 |
| Jun 2025 | 2,245,680.75 | 2,265,000.00 |
| Jul 2025 | 2,236,205.20 | 2,348,500.00 |
| Aug 2025 | 2,629,127.70 | 2,610,500.00 |
| Sep 2025 | 2,360,016.75 | 2,510,500.00 |
| Oct 2025 | 3,735,183.85 | 3,730,000.00 |
| Nov 2025 | 3,577,810.90 | 3,526,500.00 |
| Dec 2025 | 2,750,953.25 | 2,826,500.00 |

**Check 5: Discount level**

| Item | Rows | Net Sales |
|---|---:|---:|
| No discount | 33,127 | 32,709,621.00 |
| Up to 10% | 15,773 | 14,312,371.00 |
| Above 10% to 20% | 13,373 | 10,966,027.05 |
| Above 20% | 3,933 | 2,840,208.00 |

**Check 6: Day type**

| Item | Days | Net Sales |
|---|---:|---:|
| Weekday | 523 | 37,924,202.50 |
| Weekend | 208 | 22,904,024.55 |

**Check 7: Rows without a match**

| Item | Count |
|---|---:|
| Sales without Products | 0 |
| Sales without Stores | 0 |
| Sales without Date | 0 |
| Targets without Stores | 0 |
| Targets without Date | 0 |

**Check 8: Grand total**

| Item | Net Sales | Sales Target |
|---|---:|---:|
| Grand total | 60,828,227.05 | 61,012,500.00 |

### How the checks prove the relationships

- If a relationship is missing, its filter does not reach the fact table. Every row would then show the same grand total.
- Different values that add up to the grand total show that the filter arrives.
- An exact match with Python shows that it arrives at the right rows.
- Check 7 shows that no fact row is without a product, store or date.
