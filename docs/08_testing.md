# Retail Sales Dashboard: Testing

> **Status: done.** All tests passed, also after the last save.
>
> **Who tested:** Claude, an AI assistant, wrote the tests and ran the page tests by script in Power BI Desktop. The project owner ran the DAX tests the first time. Claude repeated them after the last save.

## 1. How the numbers were tested

1. `scripts/report_test_reference.py` calculates the expected values from the raw CSV files and the approved cleaning rules. It does not use Power BI.
2. `powerbi/dax/report_tests.dax` calculates the same values in the data model. The script compares both results. Amounts and counts must be equal, ratios must agree to 6 decimals and averages to 4 decimals.
3. The report pages were opened, the slicers were set, and the values on the cards were compared with the expected values.

## 2. Numeric tests

### Data model and Python

There are 14 selections with up to 15 measures each. The last one is also tested month by month, which gives 26 rows and 390 values. **Differences: 0.** The table shows Net Sales as an example.

| No. | Test | Expected (Python) | Actual (Power BI) | Result |
|---:|---|---:|---:|---|
| 1 | 2025 | 31,372,462.50 | 31,372,462.50 | Pass |
| 2 | 2024 | 29,455,764.55 | 29,455,764.55 | Pass |
| 3 | 2025, October | 3,735,183.85 | 3,735,183.85 | Pass |
| 4 | 2025, October and November | 7,312,994.75 | 7,312,994.75 | Pass |
| 5 | 2025, South | 10,500,919.25 | 10,500,919.25 | Pass |
| 6 | 2025, May, East | 321,728.95 | 321,728.95 | Pass |
| 7 | 2025, Express stores | 7,394,982.00 | 7,394,982.00 | Pass |
| 8 | 2025, North, Flagship stores | 3,128,534.95 | 3,128,534.95 | Pass |
| 9 | 2025, Electronics | 5,381,970.20 | 5,381,970.20 | Pass |
| 10 | 2024, February, East, Sports & Fitness (smallest selection) | 16,936.95 | 16,936.95 | Pass |
| 11 | 2025, Mumbai Palm Avenue | 3,299,097.15 | 3,299,097.15 | Pass |
| 12 | 2025, Bengaluru | 5,744,173.40 | 5,744,173.40 | Pass |
| 13 | 2025, June, West | 575,343.65 | 575,343.65 | Pass |
| 14 | 2024, Pune Banyan Square, year and each month | 1,314,961.85 | 1,314,961.85 | Pass |

### Report pages

| No. | Test | Expected | Actual | Result |
|---:|---|---|---|---|
| P1 | 2024, all 4 pages | ₹29.46M, ₹8.60M, 29.2%, 15,029 bills, ₹1,959.93. Target ₹29.29M, gap ₹0.17M, 100.6%, store months 131, 71, 38. Discount 6.7%, 53,408 units. No growth. | The same. Growth shows "n/a". | Pass |
| P2 | 2025, October and November, page 1 | ₹7.31M, ₹2.10M, 28.8%, 3,502 bills, ₹2,088.23, +11.4% | The same | Pass |
| P3 | 2025, May, East, all 4 pages | Net Sales ₹0.32M on every page. ₹0.09M, 27.6%, 178 bills, ₹1,807.47, -14.6%. Target ₹0.37M, gap -₹0.05M, 87.7%, store months 0, 1, 2 | The same | Pass |
| P4 | 2025, Express stores, pages 2 and 3 | ₹7.39M, ₹2.12M, 28.7%, +10.5%. Target ₹7.59M, gap -₹0.20M, 97.4%, store months 33, 24, 27 | The same | Pass |
| P5 | 2024, February, East, Sports & Fitness, page 4 | ₹0.02M, ₹0.01M, 31.0%, 9.1%, 25 units | The same | Pass |
| P6a | Click on the bar of Mumbai Palm Avenue, page 2 | ₹3.30M, ₹0.95M, 28.8%, +14.3% | The same | Pass |
| P6b | Drill down South, Karnataka, Bengaluru, then up again | ₹5.74M, ₹1.66M, 28.9%, +15.5%. After drill up ₹31.37M | The same | Pass |
| P7 | Clear all slicers | All slicers show All, Year keeps its value | The same | Pass |

### The same Net Sales on every page

Net Sales was ₹31.37M (2025), ₹29.46M (2024) and ₹0.32M (2025, May, East) on all 4 pages. There are two correct exceptions:

- The Store Type slicer exists only on pages 2 and 3. The Category slicer exists only on page 4. A choice in one of them changes only the pages that have the slicer.
- Some charts ignore a slicer on purpose. The subtitle of the chart says so.

### Refresh

| Test | Expected | Actual | Result |
|---|---|---|---|
| Home > Refresh | No error | No error, about 15 seconds | Pass |
| Data_Check in Power Query | 47 of 47 PASS | 47 of 47 PASS | Pass |
| 2025 totals after the refresh | ₹31.37M and 15,359 bills | The same | Pass |

## 3. Readability review

The pages were reviewed from three points of view: a recruiter who looks for one minute, a regional manager who uses them every week, and a strict BI reviewer.

| Problem | Page | Priority | Fixed or known limit |
|---|---|---|---|
| Growth card and last-year charts look broken in 2024, because there is no 2023 data | 1, 2 | High | Fixed. The card shows "n/a" in grey, and a note appears only for 2024. |
| Status cards show a blank when the count is zero | 3 | High | Fixed. They show 0. |
| The matrix needs a scroll bar and cuts the Total column in 2024 | 3 | High | Fixed with more width |
| Bottom 10 shows only 9 products, because the subtitle needs two lines | 4 | High | Fixed with a shorter subtitle |
| The weakest stores are hard to find in the matrix | 3 | Medium | Fixed. The lowest achievement is at the top. |
| The average line runs through the label "Home & Kitchen" | 4 | Medium | Improved. The lines are now thin, dotted and grey, and have names. The vertical line still touches this label. |
| Teal means both gross profit and growth | 1 | Medium | Fixed. Gross profit is medium blue. |
| The same product can be in the Top 10 and the Bottom 10 | 4 | Medium | Fixed with a note. A category has only 12 or 13 products. |
| Bars in the discount chart are too short to compare | 4 | Medium | Fixed. The labels need less space. |
| The two legends on page 1 have a different order | 1 | Low | Fixed. Last year is always first. |
| Average daily sales have long numbers | 4 | Low | Fixed. They are shown in ₹ K. |
| The year-to-date lines are close together | 1 | Low | Known limit. Growth is only 6.5%, and the tooltip shows it. |
| The two store charts have a different store order | 2 | Low | Known limit. Each chart is a ranking of its own measure. |
| Small selections look coarse in millions, such as ₹0.02M | All | Low | Known limit. The chart tooltips show whole rupees. |
| Month labels are slanted in the narrow target chart | 3 | Low | Known limit |
| Text is small in a screenshot on GitHub | All | Low | Known limit. Text of 10 points is about 9 pixels high when the image is 900 pixels wide. |

## 4. Performance

Measured with **View > Performance analyzer** on one Windows computer. "Refresh visuals" was used twice on each page. The table shows the second run.

| Page | Number of visuals | Slowest visual | Total time | DAX time |
|---|---:|---|---:|---:|
| Executive Overview | 16 | Year-to-Date Net Sales, 200 ms | 212 ms | 110 ms |
| Store Performance | 16 | YoY Growth % card, 220 ms | 228 ms | 68 ms |
| Target Tracking | 18 | Matrix, 252 ms | 335 ms | 111 ms |
| Product and Profit | 18 | Bottom 10 Products, 289 ms | 357 ms | 63 ms |

- Number of visuals includes slicers, buttons and text boxes.
- Total time is from the start of the first visual to the end of the last one. DAX time is the sum of all queries. Queries run at the same time as other work, so the two columns cannot be subtracted.
- The slowest single query took 30 ms.

**Conclusion:** no visual needs more than 1 second, so nothing was changed for speed. This result is only for this small data set of 66,206 sales rows. It does not show how the report would behave with much larger data.

**Unused items:** all 37 measures are used by a visual or by another measure. All columns are used by a visual, a measure, a relationship, a sort order or the hierarchy. The only exception is the hidden empty column of the `_Measures` table, which the table needs. There are no duplicate visuals.

## 5. Accessibility

The target is a contrast of 4.5 to 1 for normal text. For lines and bars, 3 to 1 is the usual target.

| Text or graphic | Contrast | Target | Result |
|---|---:|---:|---|
| Main text on white | 14.68 | 4.5 | Pass |
| Main text on the page background | 13.68 | 4.5 | Pass |
| Page title | 10.70 | 4.5 | Pass |
| Card value | 11.48 | 4.5 | Pass |
| Axis text, subtitle and "n/a" | 5.83 | 4.5 | Pass |
| Footer | 5.43 | 4.5 | Pass |
| Growth, teal | 5.47 | 4.5 | Pass |
| Decline, red | 6.57 | 4.5 | Pass |
| Button of the open page | 11.48 | 4.5 | Pass |
| Other page buttons | 9.23 | 4.5 | Pass |
| Status Met, Close, Missed | 11.00, 11.72, 9.28 | 4.5 | Pass |
| Gross profit line | 4.17 | 3 | Pass |
| Last year, grey | 3.07 | 3 | Pass |
| Target line | 5.02 | 3 | Pass |

- **Alt text:** all 68 visuals have a description for screen readers.
- **Tab order:** title, page buttons, slicers, clear button, cards, charts from left to right, footer.
- **Colour is never the only signal.** Numbers, signs, titles or tooltips show the same information.

A real screen reader was not used.

## 6. Limits of the tests

- The tests cover selected combinations and not every possible one. All 768 combinations of year, month, region and category have sales, so no slicer choice on page 4 gives an empty page.
- The expected values use the same cleaning rules as Power BI. The tests show that the rules were applied correctly, not that they are the only possible rules.
- The report was tested in Power BI Desktop on one computer and one screen size. It was not published or tested on a phone.
- Tooltips show whole rupees, so they can differ from the exact value by up to ₹0.50.

## 7. Checks after the last save

The page tests, the refresh test and the performance test were done in a project copy (`.pbip`, not part of this repository) shortly before the last save. The report was then saved as `powerbi/retail_sales_dashboard.pbix` and checked again:

| Check | Expected | Actual | Result |
|---|---|---|---|
| DAX tests in the saved file | 390 values equal to Python | 390 of 390, 0 differences | Pass |
| Measures in the saved file | The 37 measures in `powerbi/dax` | 37 of 37 are the same | Pass |
| Cards on all 4 pages, 2025 | Net Sales ₹31.37M | The same | Pass |
| Start of the report | Page 1, 2025, no other filter | The same | Pass |
| Test content | No test pages, visuals, measures or saved queries | None found | Pass |
| Theme | Equal to `powerbi/retail_theme.json` | Equal | Pass |
| Private details in the readable parts of the file | None | None found | Pass |
| File size | - | 811,540 bytes (about 0.8 MB) | - |

The data model inside the `.pbix` file is compressed, so it cannot be searched for text.

## 8. Automatic checks

GitHub runs `.github/workflows/checks.yml` after every push. If one step fails, the result is red.

| Step | What it proves |
|---|---|
| `ruff check .` | The Python code has no unused code or common mistakes |
| `scripts/verify_raw_data.py` | The raw files have the approved row counts, problems and totals |
| `scripts/reference_totals.py` | Every breakdown adds up to the approved totals |
| `scripts/measure_reference.py` | The expected measure results can be calculated from the approved data |
| `scripts/verify_artifact.py` | The `.pbix` file has the 4 pages and the right theme, its visuals use only known measures, and no test content or private details were found |
| `pytest` | The results are correct, wrong data or a changed report gives an error, and the documents have working links and the same DAX code as `powerbi/dax` |

The tests change copies of the files, never the project files. For example, they change one price, delete one sales row, remove a whole file or rename a page, and then expect a FAIL.

**Limit:** Power BI does not run on GitHub. These checks do not refresh the report or read the numbers in the data model. After a change in the report, repeat the tests in sections 2 and 7.
