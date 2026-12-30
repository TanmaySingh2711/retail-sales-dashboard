# Retail Sales Dashboard

[![Result of the automatic checks](https://github.com/TanmaySingh2711/retail-sales-dashboard/actions/workflows/checks.yml/badge.svg)](https://github.com/TanmaySingh2711/retail-sales-dashboard/actions/workflows/checks.yml)

A Power BI report that shows how 20 retail stores are doing on sales, targets and profit, so managers can see where to act.

The company is fictional and the data is synthetic. A Python script in this repository creates it.

![Executive Overview page with 2025 KPI cards, monthly sales and profit, and a comparison with last year](docs/images/dashboard_1_overview.png)

There is no online demo. You can [open the report in Power BI Desktop](#installation), or look at [all four pages](#dashboard-pages) here.

## Table of contents

- [Overview](#overview)
- [Problem](#problem)
- [Objectives](#objectives)
- [Key features](#key-features)
- [Dashboard pages](#dashboard-pages)
- [Tech stack](#tech-stack)
- [How it works](#how-it-works)
- [Dataset](#dataset)
- [Example: from raw row to clean row](#example-from-raw-row-to-clean-row)
- [Results](#results)
- [Project structure](#project-structure)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage](#usage)
- [Configuration](#configuration)
- [Running the checks](#running-the-checks)
- [Limitations](#limitations)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [License](#license)
- [Author](#author)
- [Credits](#credits)

## Overview

The project starts with four messy CSV files: sales, products, stores and monthly targets. Power Query cleans them, a data model connects them, and a 4-page Power BI report shows the result.

You can use the report to:

- check sales, profit and growth for a year, a month or a region
- see which stores miss their targets, and in which months
- find products and categories that sell well but earn little
- compare discount levels, and weekdays with weekends

The main idea is that every number should be easy to check. Python calculates the totals again from the raw files, without using Power BI, and the two results are compared.

## Problem

Sales, store details and targets often sit in separate files. In this project the files also contain duplicates, mixed date formats and prices stored as text.

With files like these, simple questions take too long to answer. Which stores missed their target? Which products really earn money? Is this year better than last year?

## Objectives

- Clean the raw files in clear steps that can be run again.
- Answer [12 business questions](docs/01_project_definition.md#22-the-12-business-questions) in one report.
- Compare daily sales with monthly targets without counting a target twice.
- Show a blank, not a misleading number, when a comparison is not possible.
- Check the totals outside Power BI.

## Key features

- **Four report pages:** an overview, stores, targets, and products with profit.
- **Shared filters:** the Year, Month and Region you choose stay the same on every page.
- **Drill-down:** open a region to see its states, cities and stores.
- **Target matrix:** each store and month is coloured as Met, Close or Missed.
- **Comparison with last year:** growth, last year's sales and year-to-date totals.
- **Margin warning:** categories with high sales but a low margin are shown in red.
- **Data cleaning:** 15 types of data problems are handled in Power Query.
- **Rejected rows:** 40 sales rows with an unknown store are kept in a separate query, not silently deleted.
- **Automatic checks:** GitHub Actions is set up to test the data, the scripts and the report file on every push.

## Dashboard pages

The first page, **Executive Overview**, is shown at the top. It covers sales, profit, bills and growth.

### Store Performance

Compares stores by sales and growth, then by region and store type.

![Store Performance page with sales by store, growth by store, sales by region and sales by store type](docs/images/dashboard_2_stores.png)

### Target Tracking

Shows target results for every store and month. The weakest stores are at the top.

![Target Tracking page with a colour-coded matrix of target achievement for 20 stores and 12 months](docs/images/dashboard_3_targets.png)

### Product and Profit

Shows which categories and products earn profit, and how the margin changes with the discount level.

![Product and Profit page with a scatter chart of categories, top and bottom 10 products, and margin by discount level](docs/images/dashboard_4_products.png)

## Tech stack

| Part | Tool | Used for |
|---|---|---|
| Report | Power BI Desktop | Pages, charts and the data model |
| Data cleaning | Power Query (M) | 12 queries that read, clean and check the files |
| Calculations | DAX | 23 main measures and 14 helper measures |
| Data and checks | Python | Creating the data and checking the totals, with the standard library only |
| Tests | pytest and Ruff | Tests and code style |
| Automation | GitHub Actions | Running the checks |

## How it works

```mermaid
flowchart LR
    G[generate_data.py] --> F[4 raw CSV files]
    F --> Q[Power Query<br/>clean and check]
    Q --> M[Data model<br/>and DAX measures]
    M --> R[4 report pages]
    F --> P[Python scripts<br/>calculate the totals again]
    P --> C[Compare]
    M --> C
```

1. `scripts/generate_data.py` creates the four CSV files. It adds a fixed number of mistakes on purpose.
2. Power Query reads the files as text, fixes the mistakes and sets the data types.
3. Sales rows with an unknown store go to a separate query. They are not in the report totals.
4. The clean tables are connected in the data model.
5. DAX measures calculate sales, profit, growth and target results for the filters you choose.
6. The Python scripts calculate the same numbers from the CSV files, so they can be compared with Power BI.

### Data model

Sales and Targets are the two fact tables, which means they hold the numbers. Both are connected to Stores and Date. Products is connected only to Sales, because targets are set for a whole store.

![Data model with Sales and Targets connected to Stores and Date, and Products connected to Sales](docs/images/data_model.png)

## Dataset

The data covers 1 January 2024 to 31 December 2025.

| File | One row is | Raw rows | Clean rows |
|---|---|---:|---:|
| `sales.csv` | One product on one bill | 66,396 | 66,206 |
| `products.csv` | One product | 102 | 100 |
| `stores.csv` | One store | 20 | 20 |
| `targets.csv` | One store's target for one month | 484 | 480 |

Prices are in Indian rupees, without GST. The [data design](docs/03_data_design.md) lists every column, every planned mistake and every pattern built into the data.

## Example: from raw row to clean row

This is a real row from `data/raw/sales.csv`. The price is text, with a rupee sign and a comma:

```text
B000116,2024-01-04,S13,P033,1,"₹1,399.00",0.00,675.57
```

After cleaning, the price is a number that can be used in calculations:

| Bill | Date | Store | Product | Quantity | Price | Discount | Cost |
|---|---|---|---|---:|---:|---:|---:|
| B000116 | 2024-01-04 | S13 | P033 | 1 | 1399.00 | 0.00 | 675.57 |

The same steps in Power Query, with the checked Sales table:

![Power Query Editor with the query groups Raw, Clean and Checks, and the cleaned Sales table with 0% errors](docs/images/power_query_steps.png)

## Results

### What the 2025 data shows

| KPI | Value |
|---|---:|
| Net sales | ₹31.37 million |
| Growth over 2024 | +6.5% |
| Gross profit | ₹9.05 million |
| Profit margin | 28.8% |
| Target achievement | 98.9% |
| Target gap | -₹0.35 million |

- Sales grew by 6.5%, but the target grew by 8.3%.
- Bengaluru Lake View ended ₹0.55 million below its target. The other 19 stores together were above theirs.
- Three stores met their target although their sales fell by 11% to 17%.
- Electronics and Grocery made 35.4% of sales, but only 12.1% of gross profit.

Many of these patterns were built into the data on purpose. See [Insights and recommendations](docs/09_insights_and_recommendations.md) for the details.

### How the report was tested

| Test | Result |
|---|---|
| Data checks in Power Query | 47 of 47 passed |
| Values from Power BI compared with Python | 390 compared, 0 differences |
| Time to refresh the visuals on a page | 212 to 357 ms on one Windows computer |

The full test record is in [Testing](docs/08_testing.md).

## Project structure

```text
retail-sales-dashboard/
├── data/raw/                        The 4 raw CSV files
├── docs/                            9 documents
│   └── images/                      Screenshots
├── powerbi/
│   ├── retail_sales_dashboard.pbix  The report
│   ├── retail_theme.json            Colours and fonts
│   ├── dax/                         Measures, Date table and test queries
│   └── powerquery/                  Cleaning code, one file per query
├── scripts/                         Creates the data and checks the numbers
├── tests/                           Automatic tests
├── .github/workflows/checks.yml     The checks that run on GitHub
├── CLAUDE.md                        Working rules for the AI assistant
├── LICENSE
└── pyproject.toml                   Test packages and tool settings
```

## Requirements

To open the report:

- Windows
- Power BI Desktop, version 2.161 or later

To run the scripts, which is optional:

- Python 3. The checks on GitHub are set to use Python 3.15.
- pip 25.1 or later, only for installing the test tools

You do not need a database, an API key or a Power BI account.

## Installation

1. Install [Power BI Desktop](https://learn.microsoft.com/en-us/power-bi/fundamentals/desktop-get-the-desktop).
2. Get the project:

   ```text
   git clone https://github.com/TanmaySingh2711/retail-sales-dashboard.git
   cd retail-sales-dashboard
   ```

   If you do not use Git, choose **Code > Download ZIP** on GitHub.
3. Open `powerbi/retail_sales_dashboard.pbix`.

The data is already stored in the report, so it works without a refresh.

## Usage

1. Start on the **Executive Overview** page. It opens with 2025 selected.
2. Choose a year, month or region at the top.
3. Use the page buttons in the header to move between pages. In Power BI Desktop, hold **Ctrl** while you click a button.
4. On **Store Performance**, use the drill-down arrows on the region chart to reach states, cities and stores.
5. Point at a bar or a line to see the exact values.
6. Choose **Clear all slicers** to remove your filters. The year stays selected.

If you choose 2024, growth shows "n/a", because there is no 2023 data.

## Configuration

There is no `.env` file, and there are no passwords or keys. You need to change one setting only if you want to **refresh** the data.

| Setting | Where | Value |
|---|---|---|
| `pDataFolder` | **Home > Transform data** in Power BI Desktop | The full path of your `data\raw\` folder, with a backslash at the end |

For example, if the project is in `C:\Projects`:

```text
C:\Projects\retail-sales-dashboard\data\raw\
```

Then choose **Close & Apply**.

## Running the checks

Run these commands from the project folder.

Check the raw data and the report file:

```text
python scripts/verify_raw_data.py
python scripts/verify_artifact.py
```

Each check prints PASS or FAIL. The first script ends like this when everything is fine:

```text
49 PASS, 0 FAIL
```

Run all tests:

```text
python -m pip install --group dev
python -m pytest
```

The tests also change copies of the files on purpose, for example one price, to prove that a mistake is found.

> **Note:** `python scripts/generate_data.py` writes the four CSV files again. You do not need it to use the report.

## Limitations

- The data is synthetic, so the results say nothing about a real market.
- Profit means gross profit. Rent, salaries and other expenses are not included.
- Only 2025 can be compared with an earlier year.
- Each store has only about 2 bills per day, so one store in one month can change a lot by chance.
- There is no data about customers, stock or visitors, so the report cannot explain why sales changed.
- Power BI Desktop runs only on Windows, and the report was not tested on a phone.
- Power BI does not run on GitHub. The automatic checks cannot read the numbers inside the `.pbix` file.

## Documentation

| Document | What you find there |
|---|---|
| [Project definition](docs/01_project_definition.md) | Business questions, users and KPI rules |
| [Environment setup](docs/02_environment_setup.md) | Power BI settings and all project files |
| [Data design](docs/03_data_design.md) | Columns, planned mistakes and expected totals |
| [Power Query cleaning](docs/04_power_query_cleaning.md) | Each cleaning step and the 47 checks |
| [Data model](docs/05_data_model.md) | Tables, relationships and the Date table |
| [DAX measures](docs/06_dax_measures.md) | Each main measure, with its code |
| [Dashboard design](docs/07_dashboard_design.md) | Pages, colours and filters |
| [Testing](docs/08_testing.md) | Test cases, speed and readability |
| [Insights and recommendations](docs/09_insights_and_recommendations.md) | Findings, evidence and next steps |

## Contributing

Found a mistake or have an idea? Please [open an issue](https://github.com/TanmaySingh2711/retail-sales-dashboard/issues) and describe it.

This project is not open source, so please ask in an issue before you change any code. If I agree in writing:

1. Fork the repository.
2. Create a branch.
3. Make your change and run the checks above.
4. Commit the change and open a pull request.

## License

All rights reserved. You may view the project, and download it to evaluate my work. Any other use needs my written permission. See [LICENSE](LICENSE) for the full terms.

## Author

**Tanmay Singh**: [GitHub](https://github.com/TanmaySingh2711) | [LinkedIn](https://www.linkedin.com/in/tanmaysingh2711/)

## Credits

Built with the help of Claude, an AI coding assistant. The documents say which parts it wrote and tested.
