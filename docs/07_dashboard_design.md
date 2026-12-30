# Retail Sales Dashboard: Dashboard Design

> **Status: built and checked.** The 4 pages are in `powerbi/retail_sales_dashboard.pbix`.
>
> **How it was built:** Claude (an AI assistant) designed the pages and wrote the theme, the helper measures and the page files in a Power BI project copy (`.pbip`) that is not part of this repository. The project owner opened the pages in Power BI Desktop, tested them and saved the report as `.pbix`.

## 1. Pages

The report has 4 pages of 1280 x 720 (16:9). The first plan had 3 pages. The store page and the target page were separated, because a matrix of 20 stores by 12 months and a list of 20 store names both need a lot of space.

### Page 1: Executive Overview

- **Purpose:** Show the health of the business in a few seconds
- **Main user:** Head of retail
- **Questions answered:** 1, 2, 3, 4

![Executive Overview](../images/dashboard_1_overview.png)

| Visual | Title | Fields | Sort | X, Y | Width x height |
|---|---|---|---|---|---|
| Slicer (dropdown) | Year | 'Date'[Year] | - | 16, 60 | 268 x 56 |
| Slicer (dropdown) | Month | 'Date'[Month] | - | 296, 60 | 268 x 56 |
| Slicer (dropdown) | Region | Stores[Region] | - | 576, 60 | 268 x 56 |
| Card | Net Sales | Net Sales | - | 16, 124 | 198 x 76 |
| Card | Gross Profit | Gross Profit | - | 226, 124 | 198 x 76 |
| Card | Profit Margin % | Profit Margin % | - | 436, 124 | 198 x 76 |
| Card | Total Bills | Total Bills | - | 646, 124 | 198 x 76 |
| Card | Average Bill Value | Average Bill Value | - | 856, 124 | 198 x 76 |
| Card | YoY Growth % | Growth Card Value | - | 1066, 124 | 198 x 76 |
| Line chart | Net Sales and Gross Profit by Month (₹ million) | X: Year Month. Y: Net Sales, Gross Profit | Year Month, ascending | 16, 208 | 1248 x 228 |
| Clustered column chart | Net Sales by Month: Selected Year and Last Year (₹ million) | X: Month. Y: Net Sales LY, Net Sales. Tooltip: YoY Growth % | Month, ascending | 16, 448 | 618 x 234 |
| Line chart | Year-to-Date Net Sales: Selected Year and Last Year (₹ million) | X: Month. Y: Net Sales YTD LY, Net Sales YTD. Tooltip: YTD Growth % | Month, ascending | 646, 448 | 618 x 234 |

- Net Sales and Gross Profit by Month (₹ million): Subtitle: All 24 months. The Year and Month slicers do not change this chart.
- Net Sales by Month: Selected Year and Last Year (₹ million): Subtitle: The Month slicer does not change this chart.
- Year-to-Date Net Sales: Selected Year and Last Year (₹ million): Subtitle: The Month slicer does not change this chart.

### Page 2: Store Performance

- **Purpose:** Show which stores and areas are strong, weak, growing or declining
- **Main user:** Regional manager
- **Questions answered:** 5, 7, 8

![Store Performance](../images/dashboard_2_stores.png)

| Visual | Title | Fields | Sort | X, Y | Width x height |
|---|---|---|---|---|---|
| Slicer (dropdown) | Year | 'Date'[Year] | - | 16, 60 | 268 x 56 |
| Slicer (dropdown) | Month | 'Date'[Month] | - | 296, 60 | 268 x 56 |
| Slicer (dropdown) | Region | Stores[Region] | - | 576, 60 | 268 x 56 |
| Slicer (dropdown) | Store Type | Stores[Store Type] | - | 856, 60 | 268 x 56 |
| Card | Net Sales | Net Sales | - | 16, 124 | 303 x 76 |
| Card | Gross Profit | Gross Profit | - | 331, 124 | 303 x 76 |
| Card | Profit Margin % | Profit Margin % | - | 646, 124 | 303 x 76 |
| Card | YoY Growth % | Growth Card Value | - | 961, 124 | 303 x 76 |
| Clustered bar chart | Net Sales by Store (₹ million) | Y: Store. X: Net Sales. Tooltip: Gross Profit, Profit Margin %, Target Achievement % | Net Sales, descending | 16, 208 | 408 x 474 |
| Clustered bar chart | Net Sales Growth by Store vs Last Year (%) | Y: Store. X: YoY Growth %. Tooltip: Net Sales, Net Sales LY | YoY Growth %, descending | 436, 208 | 408 x 474 |
| Clustered bar chart | Net Sales by Region, State, City and Store (₹ million) | Y: Location hierarchy. X: Net Sales. Tooltip: Profit Margin %, Target Achievement % | Net Sales, descending | 856, 208 | 408 x 270 |
| Clustered column chart | Net Sales by Store Type (₹ million) | X: Store Type. Y: Net Sales. Tooltip: Profit Margin % | Net Sales, descending | 856, 490 | 408 x 192 |

- Net Sales Growth by Store vs Last Year (%): Colour: Growth Color. The + and - signs show the direction too.
- Net Sales by Region, State, City and Store (₹ million): Drill-down is on.

### Page 3: Target Tracking

- **Purpose:** Show which stores met or missed their targets, and in which months
- **Main user:** Store manager and regional manager
- **Questions answered:** 6

![Target Tracking](../images/dashboard_3_targets.png)

| Visual | Title | Fields | Sort | X, Y | Width x height |
|---|---|---|---|---|---|
| Slicer (dropdown) | Year | 'Date'[Year] | - | 16, 60 | 268 x 56 |
| Slicer (dropdown) | Month | 'Date'[Month] | - | 296, 60 | 268 x 56 |
| Slicer (dropdown) | Region | Stores[Region] | - | 576, 60 | 268 x 56 |
| Slicer (dropdown) | Store Type | Stores[Store Type] | - | 856, 60 | 268 x 56 |
| Card | Sales Target | Sales Target | - | 16, 124 | 168 x 76 |
| Card | Net Sales | Net Sales | - | 196, 124 | 168 x 76 |
| Card | Target Gap | Target Gap | - | 376, 124 | 168 x 76 |
| Card | Target Achievement % | Target Achievement % | - | 556, 124 | 168 x 76 |
| Card | Store Months Met | Met Count | - | 736, 124 | 168 x 76 |
| Card | Store Months Close | Close Count | - | 916, 124 | 168 x 76 |
| Card | Store Months Missed | Missed Count | - | 1096, 124 | 168 x 76 |
| Matrix | Target Achievement by Store and Month (%), Lowest First | Rows: Store. Columns: Month. Values: Target Achievement % | Target Achievement % for the year, ascending | 16, 208 | 924 x 474 |
| Line and clustered column chart | Net Sales and Target (₹ million) | X: Month. Columns: Net Sales. Line: Sales Target. Tooltip: Target Gap, Target Achievement % | Month, ascending | 952, 208 | 312 x 310 |
| Text box | - | "Legend: Met 100% or more, Close 90% to below 100%, Missed below 90%. Colours use the exact value, before rounding. Targets are set per store per full month. They are not available by product, category or day." | - | 952, 530 | 312 x 152 |

- Target Achievement by Store and Month (%), Lowest First: Background: Status Color. The legend is in the text box on the right.

### Page 4: Product and Profit

- **Purpose:** Show where profit comes from and where the margin is low
- **Main user:** Category manager. Store manager for the day type chart.
- **Questions answered:** 9, 10, 11, 12

![Product and Profit](../images/dashboard_4_products.png)

| Visual | Title | Fields | Sort | X, Y | Width x height |
|---|---|---|---|---|---|
| Slicer (dropdown) | Year | 'Date'[Year] | - | 16, 60 | 268 x 56 |
| Slicer (dropdown) | Month | 'Date'[Month] | - | 296, 60 | 268 x 56 |
| Slicer (dropdown) | Region | Stores[Region] | - | 576, 60 | 268 x 56 |
| Slicer (dropdown) | Category | Products[Category] | - | 856, 60 | 268 x 56 |
| Card | Net Sales | Net Sales | - | 16, 124 | 240 x 76 |
| Card | Gross Profit | Gross Profit | - | 268, 124 | 240 x 76 |
| Card | Profit Margin % | Profit Margin % | - | 520, 124 | 240 x 76 |
| Card | Discount % | Discount % | - | 772, 124 | 240 x 76 |
| Card | Units Sold | Units Sold | - | 1024, 124 | 240 x 76 |
| Scatter chart | Net Sales (₹ million) and Profit Margin (%) by Category | Values: Category. X: Net Sales. Y: Profit Margin %. Tooltip: Category Flag, Gross Profit | - | 16, 208 | 520 x 474 |
| Clustered bar chart | Top 10 Products by Gross Profit (₹ K) | Y: Product. X: Gross Profit. Tooltip: Units Sold, Profit Margin % | Gross Profit, descending | 548, 208 | 352 x 290 |
| Clustered bar chart | Bottom 10 Products by Gross Profit (₹ K) | Y: Product. X: Gross Profit. Tooltip: Units Sold, Profit Margin % | Gross Profit, ascending | 912, 208 | 352 x 290 |
| Clustered column chart | Profit Margin by Discount Level (%) | X: Discount Level. Y: Profit Margin %. Tooltip: Net Sales, Discount % | Discount Level, ascending | 548, 510 | 352 x 172 |
| Clustered column chart | Average Daily Sales by Day Type (₹ K) | X: Day Type. Y: Average Daily Sales | Day Type, ascending | 912, 510 | 352 x 172 |

- Net Sales (₹ million) and Profit Margin (%) by Category: Subtitle: Red: high sales, low margin. Category slicer does not apply. Colour: Category Color. Dotted lines: average category sales and company margin. The Category slicer does not change this chart.
- Top 10 Products by Gross Profit (₹ K): Filter: Top 10 by Gross Profit
- Bottom 10 Products by Gross Profit (₹ K): Filter: Bottom 10 by Gross Profit. The subtitle explains why a product can be in both lists. Colour: Profit Color, red for a loss.
- Average Daily Sales by Day Type (₹ K): No year-over-year growth here.

### The same frame on every page

| Part | Y | Height | Content |
|---|---:|---:|---|
| Header | 8 | 44 | Page name, report title and page navigator |
| Slicer row | 60 | 56 | Up to 4 slicers and the button "Clear all slicers" |
| Card row | 124 | 76 | The main KPIs |
| Main visuals | 208 | 474 | Charts and the matrix |
| Footer | 690 | 24 | "Fictional company, synthetic data. Prices exclude GST. Profit is gross profit." |

The margin is 16 on the left and right, and the space between visuals is 12.

## 2. Questions, visuals and measures

| Question | Page | Visual | Measures |
|---|---|---|---|
| 1. Total sales, profit, margin, bills and average bill value | Executive Overview | Cards | Net Sales, Gross Profit, Profit Margin %, Total Bills, Average Bill Value |
| 2. Sales and profit by month | Executive Overview | Line chart | Net Sales, Gross Profit |
| 3. Sales compared with last year | Executive Overview | Clustered column chart and card | Net Sales, Net Sales LY, YoY Growth % |
| 4. Year to date compared with last year | Executive Overview | Line chart | Net Sales YTD, Net Sales YTD LY, YTD Growth % |
| 5. Stores with the highest and lowest sales and profit | Store Performance | Bar chart, with profit in the tooltip | Net Sales, Gross Profit |
| 6. Stores that met or missed their targets | Target Tracking | Matrix, cards and combined chart | Sales Target, Target Achievement %, Target Gap, Target Status, Store Months measures |
| 7. Region, city and store type | Store Performance | Bar chart with drill-down, and column chart | Net Sales, Profit Margin %, Target Achievement % |
| 8. Growing and declining stores | Store Performance | Bar chart | YoY Growth % |
| 9. High sales but low margin | Product and Profit | Scatter chart | Net Sales, Profit Margin %, Category Flag |
| 10. Top 10 and bottom 10 products | Product and Profit | Two bar charts | Gross Profit, Units Sold, Profit Margin % |
| 11. Margin by discount level | Product and Profit | Column chart | Profit Margin %, Discount % |
| 12. Weekdays and weekends | Product and Profit | Column chart | Average Daily Sales |

## 3. Design rules

### Colours

| Use | Colour |
|---|---|
| Main colour: this year, sales, profit | Dark blue #1F3A5F |
| Growth | Teal #0F766E |
| Gross profit line on the Executive Overview page | Medium blue #5B7FA6 |
| Last year and less important data | Grey #8A94A3 |
| Decline, loss, and high sales with low margin | Red #B42318 |
| Growth card without last year | Dark grey #5B6675 |
| Status Met | Light green #C6E7CF |
| Status Close | Light amber #FFE3A3 |
| Status Missed | Light red #F6C1BC |

- The dark text on the three status colours has a contrast of at least 9 to 1. The common minimum is 4.5 to 1.
- Colour is never the only signal. The matrix also shows the percentage, growth has a + or - sign, a loss has a minus sign, and the scatter chart has the flag as text in the tooltip.
- The theme is in `powerbi/retail_theme.json`. It was checked with the official Microsoft theme schema for version 2.161, with 0 errors.

### Text and numbers

- Font: Segoe UI. Page title 20, visual titles 12, card titles 11 so that long names fit, and all other text at least 10.
- Titles say what a visual shows and give the unit. They contain no conclusions, because the numbers change with the slicers.
- **2024:** there is no 2023 data. The growth card shows "n/a", and the titles of the growth visuals and the subtitles of the last-year charts say that there is no 2023 data. In 2025 these notes do not appear.
- Large amounts are shown in millions, such as ₹31.37M. Chart tooltips show the full amount in whole rupees. Two decimals keep small selections readable, for example ₹0.78M for one region in one month. Power BI has no built-in display unit for lakh or crore. Product profit and average daily sales are shown in thousands, because the amounts are smaller.
- The matrix shows one decimal, for example 99.6%. With 0 decimals this would be shown as 100% but keep the Close colour, which looks like a mistake. Values from 99.95% to below 100% can still have this effect.

### Why these charts

| Chart | Reason |
|---|---|
| Line | Shows a change over time |
| Clustered column | Compares two values for each month, or a few groups in a natural order |
| Horizontal bar | Ranks many items and leaves space for long names |
| Matrix with colours | Shows 20 stores and 12 months together |
| Column with line | Compares monthly sales with a target |
| Scatter | Compares two measures for each category |

Not used: pie charts and gauges, because angles are hard to compare, and 3D effects, maps and store visuals, because they add no information here.

## 4. Slicers and interactions

- **Slicers:** Year, Month and Region are on every page and synced, so a choice on one page also applies to the others. Year allows only one year, so last year and growth are not blank by mistake. All pages start with 2025, all months and all regions.
- **Edit interactions** decides which visual can filter another visual.

| Page | Filter from | Does not change | Reason |
|---|---|---|---|
| Executive Overview | Year and Month slicers | Net Sales and Gross Profit by Month | It always shows all 24 months |
| Executive Overview | Month slicer | Selected year and last year, and year to date | One month alone shows no trend |
| Executive Overview | The 24-month line chart | All other visuals | A click on a 2024 month would conflict with the Year slicer |
| Product and Profit | Category slicer | Scatter chart | One point alone cannot be compared |

- **Drill-down:** when a user drills into a region on the Store Performance page, the other visuals on the page show the same region.
- **Clear all slicers:** the button sets Month, Region, Store Type and Category back to All. In the test, Year stayed at 2025, because this slicer needs one selected year.
- **No drill-through page.** Drill-down, tooltips, synced slicers and page navigation are enough for the 12 questions and keep the report simple.
- **No growth by day type.** Last year is calculated by date, and the same date falls on another weekday.

## 5. Helper measures

These 14 measures are in the display folder **5 Formatting**. They only support the visuals. The code is in `dax/formatting_measures.dax`.

**Status Color.** Background colour for the target status: green for Met, amber for Close, red for Missed.

```dax
Status Color =
SWITCH(
    [Target Status],
    "Met", "#C6E7CF",
    "Close", "#FFE3A3",
    "Missed", "#F6C1BC"
)
```

**Growth Color.** Colour for growth: teal for growth, red for decline and grey when there is no last year.

```dax
Growth Color =
SWITCH(
    TRUE(),
    ISBLANK([YoY Growth %]), "#5B6675",
    [YoY Growth %] < 0, "#B42318",
    "#0F766E"
)
```

**Profit Color.** Bar colour for gross profit: dark blue for profit and red for loss.

```dax
Profit Color =
IF([Gross Profit] < 0, "#B42318", "#1F3A5F")
```

**Company Margin %.** Profit margin of all products together. It ignores filters on products and categories.

```dax
Company Margin % =
CALCULATE([Profit Margin %], REMOVEFILTERS(Products))
```

**Average Category Sales.** Average net sales of all categories. It ignores filters on products and categories.

```dax
Average Category Sales =
CALCULATE(
    AVERAGEX(VALUES(Products[Category]), [Net Sales]),
    REMOVEFILTERS(Products)
)
```

**Category Flag.** Shows whether a category has sales above the category average and a margin below the company margin.

```dax
Category Flag =
VAR IsHighSales = [Net Sales] > [Average Category Sales]
VAR IsLowMargin = [Profit Margin %] < [Company Margin %]
RETURN
    IF(
        NOT ISBLANK([Net Sales]),
        IF(IsHighSales && IsLowMargin, "High sales, low margin", "Other")
    )
```

**Category Color.** Marker colour for categories: red for high sales with low margin, dark blue for the others.

```dax
Category Color =
IF([Category Flag] = "High sales, low margin", "#B42318", "#1F3A5F")
```

**Growth Card Value.** Growth as text for the card. It shows n/a and not (Blank) when there is no last year.

```dax
Growth Card Value =
IF(
    ISBLANK([YoY Growth %]),
    "n/a",
    FORMAT([YoY Growth %], "+0.0%;-0.0%;0.0%")
)
```

**Growth Card Title.** Title of the growth card. It explains the empty value in 2024.

```dax
Growth Card Title =
IF(
    SELECTEDVALUE('Date'[Year]) = 2024,
    "YoY Growth: no 2023 data",
    "YoY Growth %"
)
```

**Growth Chart Title.** Title of the growth chart by store. It explains the empty chart in 2024.

```dax
Growth Chart Title =
IF(
    SELECTEDVALUE('Date'[Year]) = 2024,
    "Net Sales Growth by Store: no 2023 data",
    "Net Sales Growth by Store vs Last Year (%)"
)
```

**Last Year Note.** Subtitle of the two charts with last year. It adds a note in 2024.

```dax
Last Year Note =
"The Month slicer does not change this chart."
    & IF(SELECTEDVALUE('Date'[Year]) = 2024, " No 2023 data, so last year is empty.")
```

**Met Count.** Store months Met for the card. It shows 0 and not a blank when there are none.

```dax
Met Count =
IF(
    NOT ISBLANK([Sales Target]),
    COALESCE([Store Months Met], 0)
)
```

**Close Count.** Store months Close for the card. It shows 0 and not a blank when there are none.

```dax
Close Count =
IF(
    NOT ISBLANK([Sales Target]),
    COALESCE([Store Months Close], 0)
)
```

**Missed Count.** Store months Missed for the card. It shows 0 and not a blank when there are none.

```dax
Missed Count =
IF(
    NOT ISBLANK([Sales Target]),
    COALESCE([Store Months Missed], 0)
)
```

## 6. Checks

The full tests, the readability review, the performance and the contrast are in [08_testing.md](08_testing.md).

### Page numbers for 2025

The expected values were calculated with Python from the raw CSV files and the approved cleaning rules, independently of Power BI.

| Page | Value | Python | Power BI page |
|---|---|---:|---:|
| Executive Overview | Net Sales | 31,372,462.50 | ₹31.37M |
| Executive Overview | Gross Profit | 9,049,910.50 | ₹9.05M |
| Executive Overview | Profit Margin % | 28.85% | 28.8% |
| Executive Overview | Total Bills | 15,359 | 15,359 |
| Executive Overview | Average Bill Value | 2,042.61 | ₹2,042.61 |
| Executive Overview | YoY Growth % | +6.51% | +6.5% |
| Store Performance | Net Sales and growth of all 20 stores | 40 values | 40 of 40 match |
| Store Performance | Stores with a decline | 4 | 4 |
| Store Performance | Growth of Pune Banyan Square | -24.97% | -25.0% |
| Target Tracking | Sales Target | 31,723,500.00 | ₹31.72M |
| Target Tracking | Target Gap | -351,037.50 | -₹0.35M |
| Target Tracking | Target Achievement % | 98.89% | 98.9% |
| Target Tracking | Store months Met, Close, Missed | 116, 60, 64 | 116, 60, 64 |
| Target Tracking | Matrix cells with totals | 273 values | 273 of 273 match |
| Product and Profit | Discount % | 6.80% | 6.8% |
| Product and Profit | Units Sold | 54,210 | 54,210 |
| Product and Profit | Gross Profit of the top 10 and bottom 10 products | 20 values | 20 of 20 match |
| Product and Profit | Margin by discount level | 33.62%, 28.26%, 20.12%, 11.29% | 33.6%, 28.3%, 20.1%, 11.3% |
| Product and Profit | Average daily sales, weekday and weekend | 74,121.54 and 115,641.73 | ₹74.1K and ₹115.6K |
| Product and Profit | Categories marked red | Electronics, Grocery | Electronics, Grocery |

The exact margin is 28.8467%, so it is 28.85% with two decimals and 28.8% with one. Tooltips use the Indian digit grouping of the computer, for example ₹57,44,173.

### Interaction tests

| Test | Result |
|---|---|
| Month March and Region South on page 1 | Net Sales, Gross Profit, margin 27.9%, 408 bills, average bill ₹1,915.21 and growth +10.9% match Python |
| Same test, 24-month chart | Still shows all 24 months |
| Same test, last year and year-to-date charts | Still show all 12 months |
| Open page 2 after the selection | Year, Month and Region are the same, so the slicers are synced |
| Clear all slicers | Month and Region are All, Year stays 2025 |
| Drill down from South | Karnataka, Telangana and Tamil Nadu. The tooltip of Karnataka shows ₹57,44,173 (Python: 5,744,173.40) |
| Category Electronics on page 4 | Cards and product charts change, the scatter chart keeps all 8 categories |

### File checks

- All page files were checked with the official Microsoft report schemas: 0 errors.
- All fields on the pages exist in the data model, and no visuals overlap.
- The theme in the `.pbix` file is the same as `powerbi/retail_theme.json`.
