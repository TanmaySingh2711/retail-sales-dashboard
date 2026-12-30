# Retail Sales Dashboard: Environment Setup

## 1. Software

| Item | Value |
|---|---|
| Tool | Power BI Desktop |
| Version (from Help > About) | 2.161.851.0 64-bit (December 2026) |
| Installed from | Microsoft Store |
| Operating system | Windows |

**Power BI Desktop runs only on Windows.** It has no Mac or Linux version.

The Store version needs no admin rights and Windows updates it automatically. Building and saving a report does not need an account.

## 2. Settings

All four are in **File > Options and settings > Options**. They are set before any data is imported.

| No. | Where | Setting | Value | Reason |
|---|---|---|---|---|
| 1 | GLOBAL > Data Load | Auto date/time for new files | Off | Every new report starts without hidden date tables. |
| 2 | CURRENT FILE > Data Load | Auto date/time | Off | Power BI creates a hidden table for every date column. This project has one Date table of its own instead. |
| 3 | CURRENT FILE > Data Load | Autodetect new relationships after data is loaded | Off | We create relationships ourselves, so that we understand and control the model. |
| 4 | CURRENT FILE > Regional Settings | Locale for import | English (India) | Dates are read as day-month-year, so 05-03-2024 means 5 March and not May 3. |

GLOBAL settings belong to the computer. CURRENT FILE settings are saved inside the .pbix file, so the report must be saved after changing them. A new report file needs settings 2 to 4 checked again.

## 3. Folder structure

```text
retail-sales-dashboard/
|-- .claude/
|   `-- settings.json                           Safety rules for the AI assistant
|-- .github/
|   `-- workflows/
|       `-- checks.yml                          Automatic checks on GitHub
|-- data/
|   `-- raw/                                    Raw CSV files with deliberate problems
|       |-- products.csv
|       |-- sales.csv
|       |-- stores.csv
|       `-- targets.csv
|-- docs/
|   |-- 01_project_definition.md                Business questions and KPIs
|   |-- 02_environment_setup.md                 This file
|   |-- 03_data_design.md                       Data dictionary, problems and reference totals
|   |-- 04_power_query_cleaning.md              Cleaning rules and check results
|   |-- 05_data_model.md                        Tables, relationships and model checks
|   |-- 06_dax_measures.md                      Measures, rules for blanks and check results
|   |-- 07_dashboard_design.md                  Pages, visuals, colours and interactions
|   |-- 08_testing.md                           Tests, readability, performance and contrast
|   |-- 09_insights_and_recommendations.md      Findings, actions and limits
|   `-- images/                                 Screenshots for the README and the documents
|       |-- dashboard_1_overview.png, dashboard_2_stores.png
|       |-- dashboard_3_targets.png, dashboard_4_products.png
|       |-- data_model.png
|       `-- power_query_steps.png
|-- powerbi/
|   |-- dax/                                    DAX code used in the model
|   |   |-- calculated_columns.dax              Discount Level and its sort order
|   |   |-- date_table.dax                      The Date table
|   |   |-- formatting_measures.dax             14 helper measures for the report pages
|   |   |-- measure_checks.dax                  Checks for the measures
|   |   |-- measures.dax                        The 23 main measures
|   |   |-- model_checks.dax                    Checks for the data model
|   |   `-- report_tests.dax                    Test cases for the report
|   |-- powerquery/                             Power Query code, one file per query
|   |   |-- pDataFolder.pq
|   |   |-- Sales_Raw.pq, Products_Raw.pq, Stores_Raw.pq, Targets_Raw.pq
|   |   |-- Products.pq, Stores.pq, Targets.pq
|   |   |-- Sales_Clean.pq, Sales.pq, Sales_Rejected.pq
|   |   `-- Data_Check.pq
|   |-- retail_sales_dashboard.pbix             The Power BI report
|   `-- retail_theme.json                       Colours, fonts and visual style
|-- scripts/
|   |-- generate_data.py                        Creates the raw CSV files
|   |-- measure_reference.py                    Expected results of the measures
|   |-- reference_totals.py                     Reference totals for the data model
|   |-- report_test_reference.py                Expected results of the report tests
|   |-- verify_artifact.py                      Checks the .pbix file and looks for private details
|   `-- verify_raw_data.py                      Checks the files and prints reference totals
|-- tests/                                      Automatic tests, also with wrong data
|   |-- test_artifact.py
|   |-- test_documentation.py
|   |-- test_generator.py
|   |-- test_measures.py
|   `-- test_raw_data.py
|-- .gitattributes                              Same line endings on every computer
|-- .gitignore                                  Files that Git must not track
|-- CLAUDE.md                                   Project rules
|-- LICENSE                                     All rights reserved
|-- README.md                                   Project overview
`-- pyproject.toml                              Test packages, and settings of ruff and pytest
```

## 4. What each Power BI view is for

| Part | What it is for | Similar idea in MySQL |
|---|---|---|
| Report view | Build pages with charts, cards and slicers | No direct match. It presents query results as visuals. |
| Table view | See the loaded rows of a table | `SELECT * FROM table` |
| Model view | See tables and create relationships between them | The ER diagram and foreign keys. Unlike a foreign key, a relationship does not reject bad rows. |
| Power Query Editor | Connect to data and clean it before loading | An ETL step: a saved list of cleaning queries that runs again on every refresh |
| Visualizations pane | Choose a chart type, add fields to it and format it | Choosing which columns to select and group by |
| Data pane | List of all tables, columns and measures | The schema list in MySQL Workbench |

## 5. Troubleshooting

| Problem | What to do |
|---|---|
| The Store install fails | Check the internet connection and free disk space. Install pending Windows updates, and updates for the Store itself. Restart and try again. If it still fails, use the installer from the Microsoft Download Center, which needs admin rights. Use only one of the two versions. |
| Both versions are installed | Close Power BI. In Windows Settings > Apps > Installed apps, uninstall the downloaded version and keep the Store version. Then check the settings again, because the Store version does not copy them. |
| The .pbix file will not open | Update Power BI Desktop first, because an older version may not open a file saved by a newer one. Open Power BI first and then use File > Open. If the file is damaged, restore the last committed copy from Git. |
| The settings are missing | Check whether you are under GLOBAL or CURRENT FILE, because the two lists differ. Scroll down the Data Load page to find Time intelligence and Relationships. Menu names can change between versions, so compare with a screenshot and do not guess. |

## 6. Sources

- [Get Power BI Desktop, Microsoft Learn](https://learn.microsoft.com/en-us/power-bi/fundamentals/desktop-get-the-desktop)
- [Auto date/time in Power BI Desktop, Microsoft Learn](https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-auto-date-time)
