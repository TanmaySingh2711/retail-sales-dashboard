# Retail Sales Dashboard: Insights and Recommendations

> **The company is fictional and the data is synthetic.** Many patterns were built into the data on purpose. They are listed in [03_data_design.md](03_data_design.md#4-patterns-built-in-on-purpose) and are called "built-in patterns" here. This document shows how the dashboard supports decisions. It does not describe a real market.

"Profit" always means gross profit: net sales minus product cost. All amounts are in Indian rupees, without GST. Every number has its period: 2025, 2024 or both years.

## A. Executive summary

In 2025 the company sold goods for ₹31.37 million, which is 6.5% more than in 2024. The sales target grew faster than sales, so the year ended ₹0.35 million, or 1.1%, below target. One store, Bengaluru Lake View, had a shortfall larger than that of the whole company, although its own sales grew. Three stores met their targets although their sales fell, and Electronics and Grocery brought in 35.4% of sales but only 12.1% of profit. Average daily sales were higher on weekends, and monthly sales were highest in October and November. Both are built-in patterns.

| KPI | 2025 |
|---|---:|
| Net sales | ₹31.37 million |
| Gross profit | ₹9.05 million |
| Profit margin | 28.8% |
| Total bills | 15,359 |
| Average bill value | ₹2,042.61 |
| Target achievement | 98.9% |
| Target gap | -₹0.35 million |
| Sales growth over 2024 | +6.5% |

Sources: [06_dax_measures.md](06_dax_measures.md#8-check-results) and [08_testing.md](08_testing.md#2-numeric-tests).

## B. Six insights

The insights are in order of business importance. New numbers are calculated in section F.

### 1. Sales grew in 2025, but the target grew faster

- **Finding:** 2025 sales were higher than 2024 sales, but the company ended slightly below its target.
- **Evidence:** Net sales grew by 6.5%, from ₹29,455,764.55 (2024) to ₹31,372,462.50 (2025). The target grew by 8.3%, from ₹29,289,000 to ₹31,723,500. Target achievement was 100.6% in 2024 and 98.9% in 2025, a gap of -₹351,037.50. In 2025, 11 stores met their yearly target and 9 did not. Store months with the status Missed rose from 38 (2024) to 64 (2025). Source: [08_testing.md](08_testing.md#2-numeric-tests) and [06_dax_measures.md](06_dax_measures.md#8-check-results).
- **Where to see it:** Executive Overview, YoY Growth % card. Target Tracking, cards and matrix.
- **Why it matters:** Growth alone looks like success, and the target alone looks like failure. A manager needs both numbers.
- **Recommendation:** Hold a monthly review of every store below 90% of its target, starting with the largest gap in rupees.
- **Owner:** Head of retail
- **How to measure it:** Target Gap
- **Limit:** The data does not show how the targets were chosen. Higher bills in 16 stores and higher prices in 2025 are built-in patterns.

### 2. One store has a larger shortfall than the whole company

- **Finding:** Bengaluru Lake View missed its 2025 target by more than the company did, although its sales grew.
- **Evidence:** In 2025 the store sold ₹2,973,764 against a target of ₹3,526,500, which is 84.3% and a gap of -₹552,736. The other 19 stores together ended ₹201,698.50 above target. The store's sales grew by 13.3% over 2024. Its 2025 target was 34.4% above its 2024 sales. For the whole company this difference was 7.7%. The store had the status Missed in 10 of 12 months in 2025. Source: [06_dax_measures.md](06_dax_measures.md#8-check-results), check 4.
- **Where to see it:** Target Tracking, first row of the matrix. Store Performance, both store charts.
- **Why it matters:** The store has the third highest sales in the company. If its target is not realistic, it hides the good result of the other stores.
- **Recommendation:** Review the target of this store before asking for a performance plan. Compare the target with the store's own sales history.
- **Owner:** Regional manager
- **How to measure it:** Target Achievement % of the store
- **Limit:** The data cannot prove whether the store is weak or the target is too high. High targets for this store, Hyderabad Pearl Plaza and Mumbai Harbour Point are a built-in pattern.

### 3. Three stores met their target although their sales fell

- **Finding:** Chennai Sea Breeze, Kolkata River Gate and Lucknow Old Bridge have the status Met for 2025, but they sold less than in 2024.
- **Evidence:** Source: [06_dax_measures.md](06_dax_measures.md#8-check-results), check 4.

  | Store | Growth, 2025 over 2024 | Target achievement, 2025 |
  |---|---:|---:|
  | Lucknow Old Bridge | -17.3% | 105.6% |
  | Chennai Sea Breeze | -12.7% | 109.8% |
  | Kolkata River Gate | -10.8% | 109.1% |

  Together their sales fell by 13.1%, from ₹5,238,319.35 (2024) to ₹4,551,239.10 (2025). Their 2025 targets were 19.8% below their 2024 sales. A fourth store, Pune Banyan Square, fell by 25.0% and has the status Close.
- **Where to see it:** Store Performance, chart "Net Sales Growth by Store vs Last Year (%)". Target Tracking, Total column of the matrix.
- **Why it matters:** A report that shows only the target status would show these stores as successful and hide the decline.
- **Recommendation:** Add a rule to the monthly review: discuss every store with falling sales, even if its status is Met.
- **Owner:** Regional manager
- **How to measure it:** YoY Growth % of each store
- **Limit:** The data does not show why sales fell. The decline of these four stores is a built-in pattern.

### 4. Electronics and Grocery bring in sales but little profit

- **Finding:** These two categories have a large share of sales and a much smaller share of profit.
- **Evidence:** In 2025 they made 35.4% of net sales but 12.1% of gross profit. The 2025 margin was 8.4% for Electronics, 11.2% for Grocery and 39.3% for the other six categories together. The result for both years together is similar: 35.6% of sales and 12.4% of profit. Source: section F and [06_dax_measures.md](06_dax_measures.md#8-check-results), check 5.
- **Where to see it:** Product and Profit, scatter chart. The two categories are red.
- **Why it matters:** Growth in these categories adds much less profit per rupee of sales than growth in the others.
- **Recommendation:** Review the purchase cost and selling price of each Electronics and Grocery product, starting with the products that have the highest sales.
- **Owner:** Category manager
- **How to measure it:** Profit Margin % of the two categories
- **Limit:** This analysis did not study whether these products bring customers who also buy other items. The low margin is a built-in pattern.

### 5. The margin falls as the discount level rises

- **Finding:** Sales with a higher discount have a lower margin, and almost all of this fall is simple arithmetic.
- **Evidence:** 2025 numbers. Source: [07_dashboard_design.md](07_dashboard_design.md#6-checks) and section F.

  | Discount level | Actual margin | Margin expected from the discount alone |
  |---|---:|---:|
  | No discount | 33.6% | 33.6% |
  | Up to 10% | 28.3% | 28.0% |
  | Above 10% to 20% | 20.1% | 20.1% |
  | Above 20% | 11.3% | 11.5% |

  In 2025, 46.6% of net sales came from lines with a discount.
- **Where to see it:** Product and Profit, chart "Profit Margin by Discount Level (%)"
- **Why it matters:** A discount lowers the price but not the product cost. It makes sense only if it brings enough extra sales.
- **Recommendation:** Test before changing the discount rules. Run the same offer in some stores and not in similar stores, and compare the results.
- **Owner:** Category manager
- **How to measure it:** Gross Profit of the test stores compared with the other stores
- **Limit:** This data cannot show whether discounts bring extra sales. In the synthetic data, discounts are random and have no effect on demand.

### 6. Four products were sold at a small loss

- **Finding:** Power Bank, Cooking Oil 1 L, USB Cable and Water Bottle had a negative gross profit over both years together.
- **Evidence:** Both years, 2024 and 2025. Source: [06_dax_measures.md](06_dax_measures.md#8-check-results), check 6.

  | Product | Gross profit | Profit margin |
  |---|---:|---:|
  | Power Bank | -₹21,687.90 | -2.7% |
  | Cooking Oil 1 L | -₹10,298.49 | -2.1% |
  | USB Cable | -₹1,547.56 | -0.8% |
  | Water Bottle | -₹670.28 | -0.4% |

  The total loss was ₹34,204.23. Before discounts, the sales value of these products was ₹88,560.82 above their cost. The discounts were ₹122,765.05. By year, Water Bottle had a profit of ₹28.92 in 2024, and all four products had a loss in 2025.
- **Where to see it:** Product and Profit, chart "Bottom 10 Products by Gross Profit (₹ K)". The dashboard shows one year at a time.
- **Why it matters:** The amount is small, but the discounts were larger than the space between price and cost.
- **Recommendation:** Set a maximum discount for each of these products, so that the price does not go below the product cost.
- **Owner:** Category manager
- **How to measure it:** Gross Profit of the four products
- **Limit:** A low price can be a choice to attract customers, and the data does not show this. The very low margin of these products is a built-in pattern.

## C. Priorities

| Priority | Recommendation | Owner | KPI to track | Reason |
|---:|---|---|---|---|
| 1 | Review the target of Bengaluru Lake View | Regional manager | Target Achievement % | Its shortfall is larger than the company's gap |
| 2 | Discuss every store with falling sales, even if its status is Met | Regional manager | YoY Growth % | Target status alone hides the decline |
| 3 | Hold a monthly review of stores below 90% of target | Head of retail | Target Gap | 64 store months were Missed in 2025, up from 38 in 2024 |
| 4 | Review cost and price in Electronics and Grocery | Category manager | Profit Margin % | 35.4% of sales but 12.1% of profit in 2025 |
| 5 | Set a maximum discount for the four loss products | Category manager | Gross Profit | Simple to do, but the amount is small |
| 6 | Test discounts in some stores before changing the rules | Category manager | Gross Profit | It takes more time, and the current data cannot answer the question |

The order also considers how quickly an action can start, so it differs from the order of the insights.

## D. Limits of the analysis

- **Synthetic data.** The findings mostly show built-in patterns. They are not market discoveries.
- **Few bills.** Each store has about 2 bills per day, so one store in one month can change a lot by chance.
- **Rejected rows.** 40 sales rows have an unknown store. Their value of ₹33,171.20 (both years) is not in the totals. This equals 0.05% of net sales.
- **Two cleaning assumptions.** A blank discount means no discount (200 rows). A negative quantity is a sign mistake (50 rows).
- **One comparison year.** Only 2025 can be compared with an earlier year. Two years are not enough to call a change a trend.
- **Gross profit only.** Rent, salaries and other expenses are not in the data. A store with a good margin is not always profitable overall.
- **Targets only per store and month.** There are no targets for a product, category or day.
- **Missing data.** There is no data about customers, stock or footfall, so the reasons behind a change are not visible.

## E. Next steps

1. Document how each store target is set, so that targets can be compared fairly.
2. Add footfall data, to see whether a store has few visitors or few buyers.
3. Add stock data, to see whether missing products explain low sales.
4. Add 2026 data when it is available. The end date of the Date table must then be changed.

## F. Calculations

All input values were calculated from the raw CSV files with the functions in `scripts/measure_reference.py`. For the values that are also in documents 05 to 08, the results are the same.

### Company and stores

| New number | Formula | Result |
|---|---|---:|
| Target growth, 2025 over 2024 | 31,723,500 / 29,289,000 - 1 | 8.3% |
| Gap in percent, 2025 | 351,037.50 / 31,723,500 | 1.1% |
| Gap of the other 19 stores, 2025 | -351,037.50 - (-552,736.00) | 201,698.50 |
| Lake View: 2025 target compared with 2024 sales | 3,526,500 / 2,623,729.95 - 1 | 34.4% |
| Company: 2025 target compared with 2024 sales | 31,723,500 / 29,455,764.55 - 1 | 7.7% |
| Three stores: sales 2024 | 1,461,279.45 + 1,381,386.95 + 2,395,652.95 | 5,238,319.35 |
| Three stores: sales 2025 | 1,208,617.30 + 1,206,087.35 + 2,136,534.45 | 4,551,239.10 |
| Three stores: change | 4,551,239.10 / 5,238,319.35 - 1 | -13.1% |
| Three stores: targets 2025 | 1,144,000 + 1,098,000 + 1,957,500 | 4,199,500 |
| Three stores: 2025 targets compared with 2024 sales | 4,199,500 / 5,238,319.35 - 1 | -19.8% |
| Value of the rejected rows, both years | 33,171.20 / 60,828,227.05 | 0.05% |
| Bills per store per day, both years | 30,388 / (20 x 731) | 2.1 |

The number of stores that met their target (11 of 20) and the 10 missed months of Bengaluru Lake View are counts from the 2025 matrix on the Target Tracking page.

### Electronics and Grocery

| Period | Category | Net sales | Gross profit | Margin |
|---|---|---:|---:|---:|
| 2025 | Electronics | 5,381,970.20 | 452,412.48 | 8.4% |
| 2025 | Grocery | 5,736,228.05 | 640,938.56 | 11.2% |
| 2025 | Other six | 20,254,264.25 | 7,956,559.46 | 39.3% |
| 2025 | All | 31,372,462.50 | 9,049,910.50 | 28.8% |
| Both years | Electronics and Grocery | 21,645,229.00 | 2,191,147.72 | 10.1% |
| Both years | All | 60,828,227.05 | 17,648,091.12 | 29.0% |

| New number | Formula | Result |
|---|---|---:|
| Share of sales, 2025 | (5,381,970.20 + 5,736,228.05) / 31,372,462.50 | 35.4% |
| Share of profit, 2025 | (452,412.48 + 640,938.56) / 9,049,910.50 | 12.1% |
| Share of sales, both years | 21,645,229.00 / 60,828,227.05 | 35.6% |
| Share of profit, both years | 2,191,147.72 / 17,648,091.12 | 12.4% |

### Discounts, 2025

Without a discount, the product cost was 66.38% of the sales value. If the discount were the only difference, the margin would be:

Expected margin = 1 - 66.38% / (1 - discount %)

| Discount level | Average discount | Net sales | Expected margin |
|---|---:|---:|---:|
| No discount | 0.00% | 16,745,597.00 | 33.6% |
| Up to 10% | 7.84% | 7,437,069.50 | 28.0% |
| Above 10% to 20% | 16.96% | 5,733,222.50 | 20.1% |
| Above 20% | 25.00% | 1,456,573.50 | 11.5% |

Share of net sales with a discount: (31,372,462.50 - 16,745,597.00) / 31,372,462.50 = 46.6%.

### Products with a loss, both years

| Product | Sales value before discount minus cost | Discounts | Gross profit |
|---|---:|---:|---:|
| Power Bank | 38,353.65 | 60,041.55 | -21,687.90 |
| Cooking Oil 1 L | 26,381.91 | 36,680.40 | -10,298.49 |
| USB Cable | 12,057.94 | 13,605.50 | -1,547.56 |
| Water Bottle | 11,767.32 | 12,437.60 | -670.28 |
| **Total** | **88,560.82** | **122,765.05** | **-34,204.23** |

| Product | Gross profit 2024 | Gross profit 2025 |
|---|---:|---:|
| Power Bank | -5,520.75 | -16,167.15 |
| Cooking Oil 1 L | -4,539.00 | -5,759.49 |
| USB Cable | -911.95 | -635.61 |
| Water Bottle | 28.92 | -699.20 |
