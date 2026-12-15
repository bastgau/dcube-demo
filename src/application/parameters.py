"""Validation of the request parameters (the query string, already decoded into a dict)."""

from dataclasses import dataclass

MIN_YEAR, MAX_YEAR = 1958, 2100


class InvalidParameters(ValueError):
    def __init__(self, errors: list[str]):
        super().__init__("; ".join(errors))
        self.errors = errors


@dataclass(frozen=True)
class Parameters:
    from_year: int | None = None  # first year taken into account (inclusive)


def validate_parameters(raw: dict) -> Parameters:
    """`{"from": "2000"}` -> Parameters(from_year=2000). Raises InvalidParameters otherwise."""
    value = raw.get("from")
    if value in (None, ""):
        return Parameters()
    try:
        from_year = int(value)
    except (TypeError, ValueError):
        raise InvalidParameters(["from: a year is expected, e.g. 2000"]) from None
    if not MIN_YEAR <= from_year <= MAX_YEAR:
        raise InvalidParameters([f"from: must be between {MIN_YEAR} and {MAX_YEAR}"])
    return Parameters(from_year=from_year)
