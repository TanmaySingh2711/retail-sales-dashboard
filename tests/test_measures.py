"""The reference results must equal the numbers in the README and the documents."""

from datetime import date
from decimal import Decimal

import measure_reference as ref
import pytest
import report_test_reference as report


@pytest.fixture(scope="module")
def year_2025():
    return ref.sales_measures(ref.YEAR_DAYS[2025], {}) | ref.target_measures(ref.YEAR_DAYS[2025], {})


@pytest.mark.parametrize(
    ("measure", "expected"),
    [
        ("Net Sales", "31372462.50"),
        ("Gross Profit", "9049910.50"),
        ("Total Bills", "15359"),
        ("Sales Target", "31723500.00"),
        ("Target Gap", "-351037.50"),
        ("Net Sales LY", "29455764.55"),
        ("Store Months Met", "116"),
        ("Store Months Close", "60"),
        ("Store Months Missed", "64"),
    ],
)
def test_2025_amounts(year_2025, measure, expected):
    assert year_2025[measure] == Decimal(expected)


@pytest.mark.parametrize(
    ("measure", "expected"),
    [("Profit Margin %", "0.288"), ("Target Achievement %", "0.989"), ("YoY Growth %", "0.065")],
)
def test_2025_percentages(year_2025, measure, expected):
    assert round(year_2025[measure], 3) == Decimal(expected)


def test_no_growth_for_2024():
    result = ref.target_measures(ref.YEAR_DAYS[2024], {})
    assert result["Net Sales LY"] is None
    assert result["YoY Growth %"] is None


def test_no_target_for_part_of_a_month():
    days = ref.days_between(date(2025, 8, 1), date(2025, 8, 15))
    assert ref.target_measures(days, {})["Sales Target"] is None


def test_no_target_for_a_category():
    assert ref.target_measures(ref.YEAR_DAYS[2025], {"category": "Grocery"})["Sales Target"] is None


def test_february_2025_is_compared_with_the_leap_day():
    days = ref.days_between(date(2025, 2, 1), date(2025, 2, 28))
    assert ref.last_year(days)[-1] == date(2024, 2, 29)


@pytest.mark.parametrize(
    ("sales", "status"),
    [("100.00", "Met"), ("99.99", "Close"), ("90.00", "Close"), ("89.99", "Missed")],
)
def test_target_status_limits(sales, status):
    assert ref.status_of(Decimal(sales), Decimal("100.00")) == status


@pytest.fixture
def report_case(tmp_path):
    """Write one correct result in the format of Power BI."""
    values = report.calculate(2025, [5], {"region": "East"})
    header = ["Case", "Sort", "Name", *report.COLUMNS]
    cells = ["6", "0", "2025, May, East", *(ref.show_value(values[name]) for name in report.COLUMNS)]
    path = tmp_path / "result.txt"
    path.write_text("\t".join(f"[{name}]" for name in header) + "\n" + "\t".join(cells) + "\n", encoding="utf-8")
    return {(6, 0): values}, path


def test_equal_power_bi_result_passes(report_case, capsys):
    report.compare(*report_case)
    assert "Differences: 0" in capsys.readouterr().out


def test_different_power_bi_result_fails(report_case):
    expected, path = report_case
    text = path.read_text(encoding="utf-8")
    assert "321728.95" in text
    path.write_text(text.replace("321728.95", "321728.96"), encoding="utf-8")
    with pytest.raises(SystemExit, match="FAIL"):
        report.compare(expected, path)
