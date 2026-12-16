"""Business logic tests (src/application): no cloud, no network (the download is faked)."""

import pytest

from application import (
    InvalidParameters,
    analyze,
    compute_statistics,
    describe_file,
    validate_parameters,
)
from application.analysis import read_measures

# Excerpt in the format of the real file, with a missing value (-99.99) as in the NOAA data.
CSV = (
    "Date,Decimal Date,Average,Trend,Number of Days,Standard Deviation,Uncertainty\n"
    + "\n".join(
        f"{year}-{month:02d},0,{300 + (year - 2000) * 2 + month / 100:.2f},0,0,0,0"
        for year in range(2000, 2012)
        for month in range(1, 13)
    )
    + "\n2012-01,0,-99.99,0,0,0,0\n"
)


def test_read_measures_skips_missing_values():
    measures = read_measures(CSV)
    assert len(measures) == 12 * 12
    assert measures[-1].month == "2011-12"


def test_analyze():
    s = analyze(CSV)
    assert (s.first_month, s.last_month) == ("2000-01", "2011-12")
    assert s.minimum == {"month": "2000-01", "ppm": 300.01}
    assert s.maximum == {"month": "2011-12", "ppm": 322.12}
    assert s.increase_ppm == 22.11
    assert s.mean_by_decade == {"2000": 309.06, "2010": 321.06}
    assert s.yearly_increase_10y_ppm == 2.0  # +2 ppm per year in the excerpt


def test_analyze_from_year():
    s = analyze(CSV, from_year=2010)
    assert (s.count, s.first_month) == (24, "2010-01")
    assert s.yearly_increase_10y_ppm is None  # less than 10 years of history


def test_analyze_rejects_a_csv_without_the_expected_columns():
    with pytest.raises(ValueError):
        analyze("a,b\n1,2\n")


@pytest.mark.parametrize("raw", [{"from": "abc"}, {"from": "1900"}])
def test_invalid_parameters(raw):
    with pytest.raises(InvalidParameters):
        validate_parameters(raw)


def test_service_without_network():
    result = compute_statistics({"from": "2005"}, download_csv=lambda url: CSV)
    assert result["from"] == 2005
    assert result["first_month"] == "2005-01"
    assert result["source"].startswith("https://")


def test_describe_file():
    info = describe_file(download_csv=lambda url: CSV)
    assert (info["rows"], info["missing_values"], info["size_bytes"]) == (
        145,
        1,
        len(CSV),
    )
    assert (info["first_month"], info["last_month"]) == ("2000-01", "2011-12")
    assert info["columns"][:3] == ["Date", "Decimal Date", "Average"]
