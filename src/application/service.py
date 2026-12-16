"""What the adapters call: raw parameters in, JSON-serializable dict out."""

from collections.abc import Callable
from datetime import UTC, datetime

from application.analysis import analyze, describe
from application.parameters import validate_parameters
from application.source import CO2_URL, download


def compute_statistics(
    raw_parameters: dict,
    download_csv: Callable[[str], str] | None = None,  # replaceable in tests
) -> dict:
    """Validates the parameters, downloads the CSV, computes. May raise InvalidParameters
    (client error) or SourceUnavailable (source error)."""
    parameters = validate_parameters(raw_parameters)
    statistics = analyze(
        (download_csv or download)(CO2_URL), from_year=parameters.from_year
    )
    return {
        "source": CO2_URL,
        "computed_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "from": parameters.from_year,
        **statistics.to_dict(),
    }


def describe_file(download_csv: Callable[[str], str] | None = None) -> dict:
    """Downloads the CSV and describes it. May raise SourceUnavailable (source error)."""
    content = (download_csv or download)(CO2_URL)
    return {
        "source": CO2_URL,
        "checked_at": datetime.now(UTC).isoformat(timespec="seconds"),
        **describe(content),
    }
