# Retail Sales Dashboard: DAX Measures

> **Status: built and checked in Power BI Desktop.** All 12 checks match the Python reference (section 8). The code, format, description and folder of all 23 measures were compared with an export of the model, with 0 differences.

## 1. Where the measures are

All 23 main measures are in one table named **_Measures**. It holds no data. The code is in `powerbi/dax/measures.dax`, the checks are in `powerbi/dax/measure_checks.dax`, and `scripts/measure_reference.py` calculates the expected results from the CSV files.

The table is made with **Home > Enter data**, so Power Query also shows a query named `_Measures`. It is not part of the cleaning, and all 47 checks in Data_Check still pass. Its only column is empty and hidden.

**Who wrote the measures.** The plan was that the project owner would write 5 measures as practice. The owner dropped this item because of limited time. Claude, an AI assistant, wrote all 23 measures. The project owner added them to the model and ran the checks.

The 14 helper measures in the folder 5 Formatting are described in [07_dashboard_design.md](07_dashboard_design.md).

## 2. Measure list

The question numbers come from [01_project_definition.md](01_project_definition.md).

| Measure | Folder | Format | Simple meaning | Business questions |
|---|---|---|---|---|
| Gross Sales | 1 Base | ₹, 0 decimals | Sales value before discount. | 1, 11 (used in other measures) |
| Total Discount | 1 Base | ₹, 0 decimals | Total discount given to customers. | 11 (used in other measures) |
| Net Sales | 1 Base | ₹, 0 decimals | Sales value after discount, without GST. | 1, 2, 3, 5, 7, 9 |
| Total Cost | 1 Base | ₹, 0 decimals | Cost of the products sold. | 1 (used in profit) |
| Gross Profit | 1 Base | ₹, 0 decimals | Money left from net sales after product cost. | 1, 2, 5, 10 |
| Units Sold | 1 Base | Whole number | Number of items sold. | 10 |
| Total Bills | 1 Base | Whole number | Number of different bills. | 1 |
| Sales Target | 1 Base | ₹, 0 decimals | Sales target for complete months. Blank when a product, category, discount level or part of a month is selected. | 6, 7 |
| Profit Margin % | 2 Ratios | %, 1 decimal | Gross profit as a share of net sales. | 1, 7, 9, 11 |
| Average Bill Value | 2 Ratios | ₹, 2 decimals | Average net sales per bill. | 1 |
| Discount % | 2 Ratios | %, 1 decimal | Discount as a share of gross sales. | 11 |
| Average Daily Sales | 2 Ratios | ₹, 0 decimals | Average net sales per calendar day in the selection. | 12 |
| Target Achievement % | 3 Targets | %, 1 decimal | Net sales as a share of the sales target. | 6, 7 |
| Target Gap | 3 Targets | ₹, 0 decimals | Net sales minus sales target. A negative value means below target. | 6 |
| Target Status | 3 Targets | Text | Met is 100% of the target or more, Close is 90% to below 100%, and Missed is below 90%. | 6 |
| Store Months Met | 3 Targets | Whole number | Number of store and month pairs that met the target. | 6 |
| Store Months Close | 3 Targets | Whole number | Number of store and month pairs that were close to the target. | 6 |
| Store Months Missed | 3 Targets | Whole number | Number of store and month pairs that missed the target. | 6 |
| Net Sales LY | 4 Time | ₹, 0 decimals | Net sales in the same period last year. Blank for 2024 and when both years are selected. | 3, 8 |
| YoY Growth % | 4 Time | % with + or - | Change in net sales compared with the same period last year. | 3, 8 |
| Net Sales YTD | 4 Time | ₹, 0 decimals | Net sales from 1 January to the last selected date. Blank when both years are selected. | 4 |
| Net Sales YTD LY | 4 Time | ₹, 0 decimals | Net sales year to date for the same period last year. | 4 |
| YTD Growth % | 4 Time | % with + or - | Change in year-to-date net sales compared with last year. | 4 |

### Measures needed for each question

| Question | Measures |
|---|---|
| 1. Total sales, profit, margin and bills | Net Sales, Gross Profit, Profit Margin %, Total Bills, Average Bill Value |
| 2. Sales and profit by month | Net Sales, Gross Profit |
| 3. Sales compared with last year | Net Sales, Net Sales LY, YoY Growth % |
| 4. Year to date compared with last year | Net Sales YTD, Net Sales YTD LY, YTD Growth % |
| 5. Stores with the highest and lowest sales and profit | Net Sales, Gross Profit |
| 6. Stores that met or missed their targets | Sales Target, Target Achievement %, Target Gap, Target Status, the 3 Store Months measures |
| 7. Region, city and store type | Net Sales, Profit Margin %, Target Achievement % |
| 8. Growing and declining stores | Net Sales LY, YoY Growth % |
| 9. High sales but low margin | Net Sales, Profit Margin % |
| 10. Top 10 and bottom 10 products | Gross Profit, Units Sold |
| 11. Margin by discount level | Profit Margin %, Discount % |
| 12. Weekdays and weekends | Average Daily Sales |

## 3. Ideas behind the measures

### Why SUMX and not SUM * SUM

**Example only (made-up numbers):**

| Row | Quantity | Unit price | Quantity * price |
|---|---:|---:|---:|
| 1 | 2 | 100 | 200 |
| 2 | 3 | 50 | 150 |
| Total | 5 | 150 | **350** |

- `SUMX` calculates each row first and then adds: 200 + 150 = 350. This is correct.
- `SUM(quantity) * SUM(unit_price)` gives 5 * 150 = 750. This is wrong, because it multiplies the quantity of one row by the price of another row.

### Filter context

The filter context is the set of filters that is active when a measure is calculated. It comes from slicers, from the rows and columns of a visual, and from other filters.

Example: a table shows Net Sales by region, and a slicer is set to 2025. In the row "North", the filter context is Region = North and Year = 2025. The formula is the same in every row. Only the filter context changes, so the result changes.

### CALCULATE

`CALCULATE` calculates a measure after changing the filter context.

```dax
CALCULATE([Net Sales], 'Date'[Year] = 2024)
```

This is similar to `SELECT SUM(net_sales) FROM sales WHERE year = 2024`.

**Where the comparison stops being correct:** in SQL, a new `WHERE` condition is added to the others with AND. `CALCULATE` can also **replace** a filter. If the slicer is set to 2025, the formula above still returns the sales of 2024, because it replaces the filter on Year. In SQL, `year = 2025 AND year = 2024` would return no rows. Net Sales LY needs this: it replaces the selected dates with the dates of last year.

### ISFILTERED and ISCROSSFILTERED

| Function | TRUE when |
|---|---|
| ISFILTERED | There is a filter directly on the column, or on any column of the table |
| ISCROSSFILTERED | There is a filter on the column, on another column of the same table, or on a related table whose filter reaches it |

- **Products uses ISCROSSFILTERED(Products).** Any filter on Category or Product must hide the target. A filter on Stores or Date does not reach Products, because all relationships have a single direction.
- **Discount Level uses ISFILTERED(Sales[Discount Level]).** This column is in Sales. A filter on a store or date reaches Sales, so ISCROSSFILTERED would be TRUE for every store and every month, and the target would always be blank.

### Percentages are ratios

A margin of 29% is stored as 0.29, and the % format shows it as 29.0%. If the DAX also multiplied by 100, the report would show 2900.0%.

## 4. DAX of each measure

### Folder: 1 Base

**Gross Sales.** SUMX goes through Sales row by row, multiplies quantity by price, and adds up the results.

```dax
Gross Sales =
SUMX(Sales, Sales[quantity] * Sales[unit_price])
```

**Total Discount.** SUM is enough, because the discount is already one amount per row.

```dax
Total Discount =
SUM(Sales[discount_amount])
```

**Net Sales.** SUMX calculates the value of each row after discount and adds up the rows. Every other sales measure uses this one.

```dax
Net Sales =
SUMX(Sales, Sales[quantity] * Sales[unit_price] - Sales[discount_amount])
```

**Total Cost.** The same idea as Gross Sales, with the cost at the time of sale.

```dax
Total Cost =
SUMX(Sales, Sales[quantity] * Sales[unit_cost])
```

**Gross Profit.** It subtracts one measure from another.

```dax
Gross Profit =
[Net Sales] - [Total Cost]
```

**Units Sold.** It adds up the quantity column.

```dax
Units Sold =
SUM(Sales[quantity])
```

**Total Bills.** DISTINCTCOUNT counts each bill once, even if the bill has five rows.

```dax
Total Bills =
DISTINCTCOUNT(Sales[bill_id])
```

**Sales Target.** It compares the selected days with all days of the selected months, and checks for product filters. The target is shown only if both tests are passed.

```dax
Sales Target =
VAR SelectedDays = COUNTROWS('Date')
// All days of every month that has at least one selected day
VAR DaysInTheseMonths =
    CALCULATE(
        COUNTROWS('Date'),
        REMOVEFILTERS('Date'),
        VALUES('Date'[Year Month Key])
    )
VAR HasCompleteMonths = SelectedDays = DaysInTheseMonths
// Discount Level is in Sales, so it needs ISFILTERED. A store or date also cross-filters Sales
VAR HasProductFilter =
    ISCROSSFILTERED(Products) || ISFILTERED(Sales[Discount Level])
RETURN
    IF(
        HasCompleteMonths && NOT HasProductFilter,
        SUM(Targets[sales_target])
    )
```

### Folder: 2 Ratios

**Profit Margin %.** It divides total profit by total sales, so it never averages percentages.

```dax
Profit Margin % =
DIVIDE([Gross Profit], [Net Sales])
```

**Average Bill Value.** It divides net sales by the number of different bills.

```dax
Average Bill Value =
DIVIDE([Net Sales], [Total Bills])
```

**Discount %.** It divides total discount by gross sales.

```dax
Discount % =
DIVIDE([Total Discount], [Gross Sales])
```

**Average Daily Sales.** COUNTROWS('Date') counts the calendar days in the selection.

```dax
Average Daily Sales =
DIVIDE([Net Sales], COUNTROWS('Date'))
```

### Folder: 3 Targets

**Target Achievement %.** DIVIDE gives a blank when the target is blank.

```dax
Target Achievement % =
DIVIDE([Net Sales], [Sales Target])
```

**Target Gap.** It first checks that there is a target. Without this check, the gap would equal net sales.

```dax
Target Gap =
VAR TargetAmount = [Sales Target]
RETURN
    IF(NOT ISBLANK(TargetAmount), [Net Sales] - TargetAmount)
```

**Target Status.** SWITCH(TRUE()) returns the text of the first test that is true. The blank test comes first.

```dax
Target Status =
VAR Achievement = [Target Achievement %]
RETURN
    SWITCH(
        TRUE(),
        // This must be first, because DAX treats a blank as 0 when it compares numbers
        ISBLANK(Achievement), BLANK(),
        Achievement >= 1, "Met",
        Achievement >= 0.9, "Close",
        "Missed"
    )
```

**Store Months Met.** SUMMARIZE lists every store and month, FILTER keeps the ones with the status Met, and COUNTROWS counts them.

```dax
Store Months Met =
VAR StoreMonths =
    SUMMARIZE(Targets, Stores[store_id], 'Date'[Year Month Key])
RETURN
    IF(
        NOT ISBLANK([Sales Target]),
        COUNTROWS(FILTER(StoreMonths, [Target Status] = "Met"))
    )
```

**Store Months Close.** The same as Store Months Met, for Close.

```dax
Store Months Close =
VAR StoreMonths =
    SUMMARIZE(Targets, Stores[store_id], 'Date'[Year Month Key])
RETURN
    IF(
        NOT ISBLANK([Sales Target]),
        COUNTROWS(FILTER(StoreMonths, [Target Status] = "Close"))
    )
```

**Store Months Missed.** The same as Store Months Met, for Missed.

```dax
Store Months Missed =
VAR StoreMonths =
    SUMMARIZE(Targets, Stores[store_id], 'Date'[Year Month Key])
RETURN
    IF(
        NOT ISBLANK([Sales Target]),
        COUNTROWS(FILTER(StoreMonths, [Target Status] = "Missed"))
    )
```

### Folder: 4 Time

**Net Sales LY.** SAMEPERIODLASTYEAR moves the selected dates back one year, and CALCULATE uses these dates.

```dax
Net Sales LY =
IF(
    HASONEVALUE('Date'[Year]),
    CALCULATE([Net Sales], SAMEPERIODLASTYEAR('Date'[Date]))
)
```

**YoY Growth %.** It divides the change by last year's sales. It is blank when last year is blank.

```dax
YoY Growth % =
DIVIDE([Net Sales] - [Net Sales LY], [Net Sales LY])
```

**Net Sales YTD.** TOTALYTD adds net sales from 1 January to the last selected date.

```dax
Net Sales YTD =
IF(
    HASONEVALUE('Date'[Year]),
    TOTALYTD([Net Sales], 'Date'[Date])
)
```

**Net Sales YTD LY.** It calculates Net Sales YTD with the dates moved back one year.

```dax
Net Sales YTD LY =
IF(
    HASONEVALUE('Date'[Year]),
    CALCULATE([Net Sales YTD], SAMEPERIODLASTYEAR('Date'[Date]))
)
```

**YTD Growth %.** The same formula as YoY Growth %, for the two YTD measures.

```dax
YTD Growth % =
DIVIDE([Net Sales YTD] - [Net Sales YTD LY], [Net Sales YTD LY])
```

## 5. Rules for blanks

| Measures | Blank when | Reason |
|---|---|---|
| Sales Target, Target Achievement %, Target Gap, Target Status, Store Months | A part of a month is selected, or only weekdays or weekends | A target is set for a whole month |
| The same | A product, category or discount level is selected | A target is set for a whole store |
| Store Months Met, Close or Missed | No store and month has this status | There are no rows to count |
| Net Sales LY, YoY Growth %, Net Sales YTD LY, YTD Growth % | Only 2024 is selected | There is no data for 2023 |
| All 5 time measures | 2024 and 2025 are selected together | There is no fair single comparison |
| All ratios | The bottom value is blank or zero | DIVIDE returns a blank and not an error |

- **A blank is never replaced with 0.** A growth of 0% means "no change", and a target of 0 means "the target was zero". Both would be wrong. A blank means "there is no answer". Visuals also hide rows where all values are blank, and they would show them if the value was 0.
- **A blank must be tested first.** When DAX compares numbers, a blank counts as 0. Without the test in Target Status, a missing target would be below 0.9 and would be shown as Missed.
- **If any selected month is incomplete, the whole target is blank.** For 1 August to 15 September, August is complete but September is not. A total for only one of the two months would be misleading.

## 6. February and the leap year

2024 had a 29 February and 2025 did not. According to the Microsoft documentation, when the last two days of a month are selected, SAMEPERIODLASTYEAR runs to the end of that month. Our test gave exactly this result:

| Selection | Net Sales LY covers | Net Sales LY |
|---|---|---:|
| All of February 2025 | 1 to 29 February 2024, with the leap day | 2,081,999.40 |
| Only 28 February 2025 | Only 28 February 2024 | 65,551.85 |

29 February 2024 had net sales of 59,565.90. Without it, February 2024 would be 2,022,433.50. So 28 days are compared with 29 days, and the growth of February 2025 looks a little lower than it would for equal days.

## 7. SQL and DAX

| Task | SQL | DAX |
|---|---|---|
| Add up a column | `SUM(quantity)` | `SUM(Sales[quantity])` |
| Add up a calculation | `SUM(quantity * unit_price)` | `SUMX(Sales, Sales[quantity] * Sales[unit_price])` |
| Count different values | `COUNT(DISTINCT bill_id)` | `DISTINCTCOUNT(Sales[bill_id])` |
| Filter | `WHERE year = 2025` | A slicer, or `CALCULATE([Net Sales], 'Date'[Year] = 2025)` |
| Group | `GROUP BY region` | Put Region in the visual. The measure is calculated once for each group. |
| Previous year | `LAG(net_sales, 12) OVER (ORDER BY month)` | `CALCULATE([Net Sales], SAMEPERIODLASTYEAR('Date'[Date]))` |
| Running total | `SUM(net_sales) OVER (PARTITION BY year ORDER BY day)` | `TOTALYTD([Net Sales], 'Date'[Date])` |

`LAG` moves back a number of rows, so it gives a wrong month if one is missing. SAMEPERIODLASTYEAR moves back in the calendar.

## 8. Check results

`powerbi/dax/measure_checks.dax` was run in Power BI Desktop on 30 December 2026. All 117 result rows were compared by script with `scripts/measure_reference.py`. **Differences: 0.** Each number below is both the DAX result and the Python result.

- Money totals and counts match exactly.
- Percentages match to 6 decimals. They are shown here with 2 decimals.
- Average Bill Value and Average Daily Sales match to 4 decimals, because the fixed decimal type in Power BI stores 4 decimals.

**Check 1: Full period**

| Measure | Result |
|---|---:|
| Gross Sales | 65,241,822.00 |
| Total Discount | 4,413,594.95 |
| Net Sales | 60,828,227.05 |
| Total Cost | 43,180,135.93 |
| Gross Profit | 17,648,091.12 |
| Profit Margin % | 29.01% |
| Discount % | 6.76% |
| Units Sold | 107,618 |
| Total Bills | 30,388 |
| Average Bill Value | 2,001.72 |
| Average Daily Sales | 83,212.35 |
| Sales Target | 61,012,500.00 |

**Check 2: By year**

| Year | Net Sales | Gross Profit | Profit Margin % | Total Bills | Average Bill Value | Target Achievement % | Net Sales LY | YoY Growth % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2024 | 29,455,764.55 | 8,598,180.62 | 29.19% | 15,029 | 1,959.93 | 100.57% | (blank) | (blank) |
| 2025 | 31,372,462.50 | 9,049,910.50 | 28.85% | 15,359 | 2,042.61 | 98.89% | 29,455,764.55 | +6.51% |

**Check 3: By month**

| Month | Net Sales | Net Sales LY | YoY Growth % | Net Sales YTD | Net Sales YTD LY | YTD Growth % | Sales Target | Target Achievement % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Jan 2024 | 2,270,945.15 | (blank) | (blank) | 2,270,945.15 | (blank) | (blank) | 2,260,500.00 | 100.46% |
| Feb 2024 | 2,081,999.40 | (blank) | (blank) | 4,352,944.55 | (blank) | (blank) | 2,030,000.00 | 102.56% |
| Mar 2024 | 2,335,551.90 | (blank) | (blank) | 6,688,496.45 | (blank) | (blank) | 2,271,000.00 | 102.84% |
| Apr 2024 | 2,156,451.50 | (blank) | (blank) | 8,844,947.95 | (blank) | (blank) | 2,124,000.00 | 101.53% |
| May 2024 | 2,447,918.10 | (blank) | (blank) | 11,292,866.05 | (blank) | (blank) | 2,399,500.00 | 102.02% |
| Jun 2024 | 2,227,083.90 | (blank) | (blank) | 13,519,949.95 | (blank) | (blank) | 2,164,500.00 | 102.89% |
| Jul 2024 | 2,142,646.65 | (blank) | (blank) | 15,662,596.60 | (blank) | (blank) | 2,165,500.00 | 98.94% |
| Aug 2024 | 2,370,505.05 | (blank) | (blank) | 18,033,101.65 | (blank) | (blank) | 2,317,500.00 | 102.29% |
| Sep 2024 | 2,331,307.70 | (blank) | (blank) | 20,364,409.35 | (blank) | (blank) | 2,325,500.00 | 100.25% |
| Oct 2024 | 3,334,978.30 | (blank) | (blank) | 23,699,387.65 | (blank) | (blank) | 3,405,000.00 | 97.94% |
| Nov 2024 | 3,228,471.95 | (blank) | (blank) | 26,927,859.60 | (blank) | (blank) | 3,146,000.00 | 102.62% |
| Dec 2024 | 2,527,904.95 | (blank) | (blank) | 29,455,764.55 | (blank) | (blank) | 2,680,000.00 | 94.32% |
| Jan 2025 | 2,408,329.05 | 2,270,945.15 | +6.05% | 2,408,329.05 | 2,270,945.15 | +6.05% | 2,398,000.00 | 100.43% |
| Feb 2025 | 2,222,063.60 | 2,081,999.40 | +6.73% | 4,630,392.65 | 4,352,944.55 | +6.37% | 2,142,500.00 | 103.71% |
| Mar 2025 | 2,379,709.15 | 2,335,551.90 | +1.89% | 7,010,101.80 | 6,688,496.45 | +4.81% | 2,479,500.00 | 95.98% |
| Apr 2025 | 2,237,620.45 | 2,156,451.50 | +3.76% | 9,247,722.25 | 8,844,947.95 | +4.55% | 2,310,500.00 | 96.85% |
| May 2025 | 2,589,761.85 | 2,447,918.10 | +5.79% | 11,837,484.10 | 11,292,866.05 | +4.82% | 2,575,500.00 | 100.55% |
| Jun 2025 | 2,245,680.75 | 2,227,083.90 | +0.84% | 14,083,164.85 | 13,519,949.95 | +4.17% | 2,265,000.00 | 99.15% |
| Jul 2025 | 2,236,205.20 | 2,142,646.65 | +4.37% | 16,319,370.05 | 15,662,596.60 | +4.19% | 2,348,500.00 | 95.22% |
| Aug 2025 | 2,629,127.70 | 2,370,505.05 | +10.91% | 18,948,497.75 | 18,033,101.65 | +5.08% | 2,610,500.00 | 100.71% |
| Sep 2025 | 2,360,016.75 | 2,331,307.70 | +1.23% | 21,308,514.50 | 20,364,409.35 | +4.64% | 2,510,500.00 | 94.01% |
| Oct 2025 | 3,735,183.85 | 3,334,978.30 | +12.00% | 25,043,698.35 | 23,699,387.65 | +5.67% | 3,730,000.00 | 100.14% |
| Nov 2025 | 3,577,810.90 | 3,228,471.95 | +10.82% | 28,621,509.25 | 26,927,859.60 | +6.29% | 3,526,500.00 | 101.46% |
| Dec 2025 | 2,750,953.25 | 2,527,904.95 | +8.82% | 31,372,462.50 | 29,455,764.55 | +6.51% | 2,826,500.00 | 97.33% |

**Check 4: By store, 2025**

| Store | Net Sales | Gross Profit | Profit Margin % | Sales Target | Target Gap | Target Achievement % | Target Status | YoY Growth % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Ahmedabad Kite Market | 1,585,493.35 | 465,881.27 | 29.38% | 1,423,500.00 | 161,993.35 | 111.38% | Met | +20.33% |
| Bengaluru Hill Road | 1,676,171.10 | 496,009.86 | 29.59% | 1,563,500.00 | 112,671.10 | 107.21% | Met | +19.81% |
| Bengaluru Lake View | 2,973,764.00 | 851,729.32 | 28.64% | 3,526,500.00 | -552,736.00 | 84.33% | Missed | +13.34% |
| Bengaluru Tech Corner | 1,094,238.30 | 314,478.43 | 28.74% | 1,068,000.00 | 26,238.30 | 102.46% | Met | +15.21% |
| Bhubaneswar Lotus Point | 1,324,753.55 | 383,387.54 | 28.94% | 1,387,000.00 | -62,246.45 | 95.51% | Close | +9.71% |
| Chandigarh Green Square | 1,108,378.45 | 312,183.28 | 28.17% | 1,061,500.00 | 46,878.45 | 104.42% | Met | +20.27% |
| Chennai Sea Breeze | 1,206,087.35 | 341,394.36 | 28.31% | 1,098,000.00 | 108,087.35 | 109.84% | Met | -12.69% |
| Chennai Temple Street | 1,017,313.10 | 291,566.25 | 28.66% | 1,006,000.00 | 11,313.10 | 101.12% | Met | +2.17% |
| Delhi Garden Lane | 1,575,264.35 | 461,428.02 | 29.29% | 1,541,500.00 | 33,764.35 | 102.19% | Met | +12.42% |
| Delhi Riverside | 3,128,534.95 | 899,053.21 | 28.74% | 3,086,500.00 | 42,034.95 | 101.36% | Met | +14.14% |
| Hyderabad Pearl Plaza | 1,500,183.65 | 421,495.25 | 28.10% | 1,731,000.00 | -230,816.35 | 86.67% | Missed | +11.37% |
| Hyderabad Rock Garden | 1,033,161.75 | 306,928.42 | 29.71% | 1,042,500.00 | -9,338.25 | 99.10% | Close | +16.22% |
| Jaipur Pink Arcade | 1,376,385.00 | 397,922.03 | 28.91% | 1,467,500.00 | -91,115.00 | 93.79% | Close | +7.14% |
| Kolkata River Gate | 2,136,534.45 | 633,831.24 | 29.67% | 1,957,500.00 | 179,034.45 | 109.15% | Met | -10.82% |
| Kolkata Tram Corner | 992,392.30 | 274,619.55 | 27.67% | 1,047,500.00 | -55,107.70 | 94.74% | Close | +5.43% |
| Lucknow Old Bridge | 1,208,617.30 | 354,961.17 | 29.37% | 1,144,000.00 | 64,617.30 | 105.65% | Met | -17.29% |
| Mumbai Harbour Point | 1,174,897.65 | 340,968.56 | 29.02% | 1,346,500.00 | -171,602.35 | 87.26% | Missed | +10.52% |
| Mumbai Palm Avenue | 3,299,097.15 | 950,595.93 | 28.81% | 3,162,500.00 | 136,597.15 | 104.32% | Met | +14.30% |
| Pune Banyan Square | 986,594.30 | 269,070.24 | 27.27% | 1,043,000.00 | -56,405.70 | 94.59% | Close | -24.97% |
| Pune Station Side | 974,600.45 | 282,406.57 | 28.98% | 1,019,500.00 | -44,899.55 | 95.60% | Close | +4.34% |

**Check 5: By category**

| Category | Net Sales | Gross Profit | Profit Margin % | Discount % |
|---|---:|---:|---:|---:|
| Beauty & Care | 3,171,127.95 | 1,298,416.10 | 40.94% | 6.91% |
| Clothing | 9,415,569.65 | 4,135,210.51 | 43.92% | 6.76% |
| Electronics | 10,402,629.00 | 918,261.93 | 8.83% | 6.58% |
| Footwear | 9,121,209.00 | 3,557,864.29 | 39.01% | 6.66% |
| Grocery | 11,242,600.00 | 1,272,885.79 | 11.32% | 6.86% |
| Home & Kitchen | 7,454,616.80 | 2,572,757.26 | 34.51% | 6.80% |
| Sports & Fitness | 5,209,097.05 | 1,850,563.14 | 35.53% | 6.90% |
| Stationery & Toys | 4,811,377.60 | 2,042,132.10 | 42.44% | 6.85% |

**Check 6: Top 10 and bottom 10 products by gross profit**

| Rank and product | Gross Profit | Units Sold | Profit Margin % |
|---|---:|---:|---:|
| 1. Formal Shoes | 656,590.76 | 710 | 44.04% |
| 2. Chino Trousers | 656,057.59 | 1,148 | 46.71% |
| 3. Denim Jeans | 632,395.73 | 1,038 | 42.93% |
| 4. Woollen Sweater | 603,122.52 | 952 | 48.02% |
| 5. Ankle Boots | 521,114.17 | 656 | 33.76% |
| 6. Casual Sneakers | 504,504.63 | 749 | 41.53% |
| 7. Pressure Cooker 3 L | 493,892.74 | 997 | 30.67% |
| 8. Remote Control Car | 488,703.42 | 945 | 41.82% |
| 9. Dinner Set 18 Pieces | 478,463.80 | 657 | 38.15% |
| 10. Rain Jacket | 423,142.96 | 668 | 41.88% |
| 91. Geometry Box | 34,609.05 | 560 | 36.52% |
| 92. Family Biscuit Pack | 32,361.80 | 4,320 | 7.92% |
| 93. Skipping Rope | 31,373.82 | 390 | 34.16% |
| 94. Phone Charger | 29,348.46 | 476 | 9.19% |
| 95. Sugar 1 kg | 27,527.54 | 4,536 | 13.01% |
| 96. Ball Pen Pack | 26,727.35 | 749 | 37.69% |
| 97. Water Bottle | -670.28 | 424 | -0.42% |
| 98. USB Cable | -1,547.56 | 648 | -0.83% |
| 99. Cooking Oil 1 L | -10,298.49 | 3,098 | -2.06% |
| 100. Power Bank | -21,687.90 | 643 | -2.74% |

**Check 7: By discount level**

| Discount level | Net Sales | Gross Profit | Profit Margin % | Discount % |
|---|---:|---:|---:|---:|
| No discount | 32,709,621.00 | 11,053,440.13 | 33.79% | 0.00% |
| Up to 10% | 14,312,371.00 | 4,032,550.85 | 28.18% | 7.90% |
| Above 10% to 20% | 10,966,027.05 | 2,230,259.64 | 20.34% | 16.96% |
| Above 20% | 2,840,208.00 | 331,840.50 | 11.68% | 25.00% |

**Check 8: By day type**

| Day type | Days | Net Sales | Average Daily Sales |
|---|---:|---:|---:|
| Weekday | 523 | 37,924,202.50 | 72,512.82 |
| Weekend | 208 | 22,904,024.55 | 110,115.50 |

**Check 9: Store months**

| Period | Store Months Met | Store Months Close | Store Months Missed |
|---|---:|---:|---:|
| Full period | 247 | 131 | 102 |

247 + 131 + 102 = 480.

**Check 10: Selections where the target must be blank**

| Selection | Net Sales | Sales Target | Target Achievement % | Target Gap | Target Status | Net Sales LY | YoY Growth % |
|---|---:|---:|---:|---:|---:|---:|---:|
| One day: 15 Aug 2025 | 71,990.60 | (blank) | (blank) | (blank) | (blank) | 60,823.75 | +18.36% |
| Half a month: 1 to 15 Aug 2025 | 1,256,519.10 | (blank) | (blank) | (blank) | (blank) | 1,134,294.75 | +10.78% |
| One and a half months: 1 Aug to 15 Sep 2025 | 3,771,877.70 | (blank) | (blank) | (blank) | (blank) | 3,574,017.85 | +5.54% |
| Weekends only | 22,904,024.55 | (blank) | (blank) | (blank) | (blank) | (blank) | (blank) |
| One category in 2025 | 5,736,228.05 | (blank) | (blank) | (blank) | (blank) | 5,506,371.95 | +4.17% |
| One product in 2025 | 845,792.80 | (blank) | (blank) | (blank) | (blank) | 868,426.90 | -2.61% |
| One discount level in 2025 | 7,437,069.50 | (blank) | (blank) | (blank) | (blank) | 6,875,301.50 | +8.17% |

The three Store Months measures are also blank in all 7 rows.

**Check 11: Time selections**

| Selection | Net Sales | Net Sales LY | YoY Growth % | Net Sales YTD | Net Sales YTD LY | YTD Growth % |
|---|---:|---:|---:|---:|---:|---:|
| 2024 alone | 29,455,764.55 | (blank) | (blank) | 29,455,764.55 | (blank) | (blank) |
| Both years together | 60,828,227.05 | (blank) | (blank) | (blank) | (blank) | (blank) |
| February 2025 | 2,222,063.60 | 2,081,999.40 | +6.73% | 4,630,392.65 | 4,352,944.55 | +6.37% |
| One day: 28 Feb 2025 | 69,867.45 | 65,551.85 | +6.58% | 4,630,392.65 | 4,293,378.65 | +7.85% |
| One day: 10 Mar 2025 | 54,660.55 | 97,237.40 | -43.79% | 5,421,235.05 | 5,101,154.85 | +6.27% |

**Check 12: Bills by category**

| Item | Total Bills |
|---|---:|
| Full period | 30,388 |
| Sum of the 8 categories | 58,185 |

The sum is higher because one bill can contain several categories. It is counted once in each category, but only once in the total.

**Extra test: dates with gaps**

| Selection | Net Sales LY | Net Sales YTD LY |
|---|---:|---:|
| January and March 2025 | 4,606,497.05 | 6,688,496.45 |
| Weekends 2025 | 8,914,034.20 | 29,225,344.65 |

## 9. Limits

- **Bills by category cannot be added up.** One bill can contain several categories and is counted once in each of them. The total counts it only once.
- **Weekends compared with last year.** Net Sales LY moves dates and not weekdays. A Saturday in 2025 is not a Saturday in 2024, so growth by day type has no clear meaning.
- **Dates with gaps.** The Microsoft documentation says that DATEADD, which works like SAMEPERIODLASTYEAR in the classic form, returns an error if the selected dates have gaps. In our version it did not: January and March 2025 together gave the correct result (section 8). Another Power BI version may behave differently.

## 10. Sources

- [DAX query view, Microsoft Learn](https://learn.microsoft.com/en-us/power-bi/transform-model/dax-query-view)
- [SAMEPERIODLASTYEAR, Microsoft Learn](https://learn.microsoft.com/en-us/dax/sameperiodlastyear-function-dax)
- [DATEADD, Microsoft Learn](https://learn.microsoft.com/en-us/dax/dateadd-function-dax)
- [ISFILTERED](https://learn.microsoft.com/en-us/dax/isfiltered-function-dax) and [ISCROSSFILTERED](https://learn.microsoft.com/en-us/dax/iscrossfiltered-function-dax), Microsoft Learn
