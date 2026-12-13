import pandas as pd
import pytest

from report.analysis import build_report
from report.cleaning import clean_sales, normalize_name, parse_date, parse_number, STORE_ALIASES


@pytest.mark.parametrize(
    "raw, expected",
    [(85, 85.0), ("85,50", 85.5), ("85 грн", 85.0), ("60 UAH", 60.0), ("3 pcs", 3.0),
     ("1.250.00", 1250.0), (None, None), ("abc", None)],
)
def test_parse_number(raw, expected):
    assert parse_number(raw) == expected


@pytest.mark.parametrize("raw", ["05.03.2026", "2026-03-05", "05/03/2026", pd.Timestamp("2026-03-05")])
def test_parse_date_formats(raw):
    assert parse_date(raw) == pd.Timestamp("2026-03-05")


@pytest.mark.parametrize("raw, expected", [(" kyiv ", "Kyiv"), ("Kiev", "Kyiv"), ("KYIV", "Kyiv"), (None, None)])
def test_normalize_store(raw, expected):
    assert normalize_name(raw, STORE_ALIASES) == expected


def test_clean_sales_end_to_end():
    raw = pd.DataFrame(
        {
            "Date": ["01.02.2026", "2026-02-01", "01.02.2026", None, "bad date"],
            "Store": ["kyiv", "Kiev", "kyiv", None, "Lviv"],
            "Product": ["Latte", "latte ", "Latte", None, "Latte"],
            "Qty": [2, "2", 2, None, 1],
            "Price": ["80 грн", 80, "80 грн", None, 80],
            "Manager": ["Olena K.", "Olena K.", "Olena K.", None, None],
        }
    )
    clean, log = clean_sales(raw)

    # row 2 is the same sale as row 1 once cleaned -> duplicate; row 3 is an exact dupe;
    # row 4 is empty; row 5 has an unparseable date
    assert len(clean) == 1
    assert clean.loc[0, "Store"] == "Kyiv"
    assert clean.loc[0, "Revenue"] == 160.0
    assert log.rows_in == 5 and log.rows_out == 1


def test_missing_columns_raise():
    with pytest.raises(ValueError, match="missing columns"):
        clean_sales(pd.DataFrame({"Date": [], "Store": []}))


def test_report_totals_match():
    from generate_sample_data import generate

    clean, _ = clean_sales(generate(n_rows=300))
    report = build_report(clean)
    assert report.by_month["Revenue"].sum() == pytest.approx(clean["Revenue"].sum())
    assert report.by_store["Share of revenue"].sum() == pytest.approx(1.0)
