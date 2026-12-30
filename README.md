# Retail Sales Dashboard

[![Result of the automatic checks](https://github.com/TanmaySingh2711/retail-sales-dashboard/actions/workflows/checks.yml/badge.svg)](https://github.com/TanmaySingh2711/retail-sales-dashboard/actions/workflows/checks.yml)

A 4-page Power BI dashboard that helps a retail chain with 20 stores see its sales, targets and profit, and decide where to act.

> **Note:** The company is fictional and the data is synthetic.

![Executive Overview page with 2025 KPI cards, monthly sales and profit, and a comparison with last year](images/dashboard_1_overview.png)

## Key results

| KPI, 2025 | Value |
|---|---:|
| Net sales | ₹31.37 million |
| Growth over 2024 | +6.5% |
| Gross profit | ₹9.05 million |
| Profit margin | 28.8% |
| Target achievement | 98.9% |
| Target gap | -₹0.35 million |

- **Growth without reaching the target:** 2025 sales grew by 6.5%, but the target grew by 8.3%.
- **One store's shortfall is larger than the company's gap:** Bengaluru Lake View ended 2025 ₹0.55 million below target. The other 19 stores together were above target.
- **Target status can hide a decline:** three stores met their 2025 target although their sales fell by 11% to 17%.
- **Sales are not profit:** Electronics and Grocery made 35.4% of 2025 sales but only 12.1% of gross profit.

All six insights, with evidence and recommendations, are in [Insights and recommendations](docs/09_insights_and_recommendations.md). Many of these patterns were built into the synthetic data on purpose.

## Business problem

Managers get separate files for sales, stores and targets. Because the files are not connected, they cannot quickly see which stores miss their targets, which products earn profit, and how this year compares with last year. This project cleans and connects the files and answers 12 business questions in one report.

## Tools

- **Power BI Desktop** for the data model and the report
- **Power Query (M)** for data cleaning
- **DAX** for the measures
- **Python** for creating the data and for independent checks
- **Git and GitHub** for version control

## Dashboard pages

The first page, Executive Overview, is shown above. It answers how the business is doing compared with last year.

### Store Performance

Which stores are strong or weak, and which are growing or declining? The region chart can be opened down to state, city and store.

![Store Performance page with sales by store, growth by store, sales by region and sales by store type](images/dashboard_2_stores.png)

### Target Tracking

Which stores met or missed their targets, and in which months? The weakest stores are at the top.

![Target Tracking page with a colour-coded matrix of target achievement for 20 stores and 12 months](images/dashboard_3_targets.png)

### Product and Profit

Which categories and products earn profit, and how does the margin change with the discount level?

![Product and Profit page with a scatter chart of categories, top and bottom 10 products, and margin by discount level](images/dashboard_4_products.png)

## Skills shown

| Skill | Where it is used |
|---|---|
| Data cleaning | 15 types of data problems fixed in Power Query: [cleaning](docs/04_power_query_cleaning.md), [code](powerquery) |
| Star schema | Two fact tables that share dimensions: [data model](docs/05_data_model.md) |
| DAX measures | 23 business and 14 helper measures: [measures](docs/06_dax_measures.md), [code](dax) |
| Time comparison | Last year, growth and year to date: [measures](docs/06_dax_measures.md) |
| Target tracking | Monthly targets compared with daily sales, for full months only: [measures](docs/06_dax_measures.md) |
| Report design | Layout, colours, interactions and accessibility: [design](docs/07_dashboard_design.md) |
| Testing | Python checks, page tests and performance: [testing](docs/08_testing.md), [scripts](scripts) |
| Business analysis | Findings with owner, KPI and limits: [insights](docs/09_insights_and_recommendations.md) |

## Data model

Sales (66,206 rows) and Targets (480 rows) are fact tables. They share the Stores and Date tables, and Products filters Sales only. This keeps daily sales and monthly targets separate, so no target is counted twice.

![Data model with Sales and Targets connected to Stores and Date, and Products connected to Sales](images/data_model.png)

## A DAX example

This measure gives each store a target status. It tests for a blank first, so that a missing target is not shown as "Missed".

```dax
Target Status =
VAR Achievement = [Target Achievement %]
RETURN
    SWITCH(
        TRUE(),
        ISBLANK(Achievement), BLANK(),
        Achievement >= 1, "Met",
        Achievement >= 0.9, "Close",
        "Missed"
    )
```

## Data cleaning

The raw files contain deliberate problems, such as duplicates, two date formats, prices stored as text and unknown stores. Power Query fixes them step by step. 40 sales rows with an unknown store are kept in a separate query and are not in the totals. Details are in [Power Query cleaning](docs/04_power_query_cleaning.md).

![Power Query Editor with the query groups Raw, Clean and Checks, and the cleaned Sales table with 0% errors](images/power_query_steps.png)

## How the numbers were checked

- **47 data checks** in Power Query compare row counts, problem counts and totals with expected values. All passed.
- **390 values** from the final report file were compared with a separate Python calculation. There were 0 differences.
- **Automatic checks** run on GitHub after every push. They check the raw data, the reference results and the report file, and they also test that wrong data is found. Power BI does not run on GitHub, so the numbers inside the `.pbix` file are not part of these checks.
- The report pages were also tested with different slicers, clicks and a data refresh. See [Testing](docs/08_testing.md).

## The 12 business questions

| No. | Question | Page |
|---:|---|---|
| 1 | What are the total sales, profit, profit margin, number of bills and average bill value? | Executive Overview |
| 2 | How do sales and profit change month by month? | Executive Overview |
| 3 | How do sales compare with the same period last year? | Executive Overview |
| 4 | How do year-to-date sales compare with last year's year-to-date sales? | Executive Overview |
| 5 | Which stores have the highest and lowest sales and profit? | Store Performance |
| 6 | Which stores met or missed their sales targets, overall and by month? | Target Tracking |
| 7 | How does performance differ by region, city and store type? | Store Performance |
| 8 | Which stores are growing or declining compared with last year? | Store Performance |
| 9 | Which categories have high sales but a low profit margin? | Product and Profit |
| 10 | Which 10 products earn the most profit, and which 10 earn the least? | Product and Profit |
| 11 | How does profit margin differ between discount levels? | Product and Profit |
| 12 | How do sales differ between weekdays and weekends? | Product and Profit |

## Folder structure

```text
retail-sales-dashboard/
|-- .claude/      Safety rules for the AI assistant
|-- .github/      The automatic checks on GitHub
|-- data/raw/     4 raw CSV files
|-- dax/          Measures, Date table, calculated columns and test queries
|-- docs/         9 documents
|-- images/       Screenshots
|-- powerbi/      The report (.pbix) and its theme
|-- powerquery/   Power Query code, one file per query
|-- scripts/      Python scripts for the data and the checks
|-- tests/        Automatic tests (pytest)
|-- CLAUDE.md     Working rules for the AI assistant
|-- LICENSE       All rights reserved
`-- README.md
```

## How to open it

The report is not published online. Download the file and open it on your computer.

1. Install Power BI Desktop on Windows, version 2.161 or later.
2. Download [retail_sales_dashboard.pbix](powerbi/retail_sales_dashboard.pbix) and open it. The data is stored in the file, so no refresh is needed.
3. To refresh the data, download the whole project. Choose **Home > Transform data**, set the parameter **pDataFolder** to your own `data\raw\` folder, with a backslash at the end, and choose **Close & Apply**.

## How to run the checks

This is optional. The scripts need Python 3 and no extra packages:

```text
python scripts/verify_raw_data.py
python scripts/verify_artifact.py
```

The tests need two packages:

```text
python -m pip install -r requirements-dev.txt
python -m pytest
```

## Limits

- The data is synthetic, so the findings are not market facts.
- Profit is gross profit. Rent, salaries and other expenses are not included.
- Only 2025 can be compared with an earlier year.
- Each store has only about 2 bills per day, so results for one store in one month can change by chance.
- There is no data about customers, stock or footfall, so the report cannot show why sales changed.

The full list is in [Insights and recommendations](docs/09_insights_and_recommendations.md#d-limits-of-the-analysis).

## Documentation

1. [Project definition](docs/01_project_definition.md)
2. [Environment setup](docs/02_environment_setup.md)
3. [Data design](docs/03_data_design.md)
4. [Power Query cleaning](docs/04_power_query_cleaning.md)
5. [Data model](docs/05_data_model.md)
6. [DAX measures](docs/06_dax_measures.md)
7. [Dashboard design](docs/07_dashboard_design.md)
8. [Testing](docs/08_testing.md)
9. [Insights and recommendations](docs/09_insights_and_recommendations.md)

## How it was built

Built with an AI coding assistant. Its working rules are in [CLAUDE.md](CLAUDE.md), and the checks are described in [docs/08_testing.md](docs/08_testing.md).

## License

All rights reserved. You may view this project and open it to evaluate my work. Any other use needs my written permission. See [LICENSE](LICENSE).

## Author

Tanmay Singh: [GitHub](https://github.com/TanmaySingh2711) | [LinkedIn](https://www.linkedin.com/in/tanmaysingh2711/)
