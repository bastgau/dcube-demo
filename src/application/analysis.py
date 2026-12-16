"""Pure computations: CSV text in, statistics out. No I/O here."""

import csv
import io
from dataclasses import asdict, dataclass
from statistics import fmean, median

MONTH_COLUMN = "Date"  # "1958-03"
VALUE_COLUMN = "Average"  # ppm


@dataclass(frozen=True)
class Measure:
    month: str  # "YYYY-MM"
    ppm: float

    @property
    def year(self) -> int:
        return int(self.month[:4])


@dataclass(frozen=True)
class Statistics:
    count: int
    first_month: str
    last_month: str
    first_ppm: float
    last_ppm: float
    increase_ppm: float
    increase_pct: float
    minimum: dict  # {"month": ..., "ppm": ...}
    maximum: dict
    median_ppm: float
    mean_by_decade: dict  # {"1960": 316.9, ...}
    yearly_increase_10y_ppm: (
        float | None
    )  # average slope over the last 10 complete years

    def to_dict(self) -> dict:
        return asdict(self)


def read_measures(csv_text: str) -> list[Measure]:
    """Reads the CSV and skips missing values (encoded as negative numbers in the NOAA data)."""
    reader = csv.DictReader(io.StringIO(csv_text))
    if reader.fieldnames is None or not {MONTH_COLUMN, VALUE_COLUMN} <= set(
        reader.fieldnames
    ):
        raise ValueError(f"expected columns: {MONTH_COLUMN}, {VALUE_COLUMN}")
    measures = []
    for row in reader:
        try:
            ppm = float(row[VALUE_COLUMN])
        except (TypeError, ValueError):
            continue
        if ppm > 0:
            measures.append(Measure(month=row[MONTH_COLUMN], ppm=ppm))
    return sorted(measures, key=lambda m: m.month)


def describe(csv_text: str) -> dict:
    """What the file contains: size, rows, columns, period covered, missing values."""
    reader = csv.DictReader(io.StringIO(csv_text))
    rows = sum(1 for _ in reader)
    measures = read_measures(csv_text)
    return {
        "size_bytes": len(csv_text.encode("utf-8")),
        "columns": list(reader.fieldnames or []),
        "rows": rows,
        "missing_values": rows - len(measures),
        "first_month": measures[0].month if measures else None,
        "last_month": measures[-1].month if measures else None,
    }


def yearly_means(measures: list[Measure]) -> dict[int, float]:
    by_year: dict[int, list[float]] = {}
    for m in measures:
        by_year.setdefault(m.year, []).append(m.ppm)
    return {year: fmean(values) for year, values in by_year.items()}


def analyze(csv_text: str, from_year: int | None = None) -> Statistics:
    measures = [
        m for m in read_measures(csv_text) if from_year is None or m.year >= from_year
    ]
    if not measures:
        raise ValueError("no measure for this period")

    first, last = measures[0], measures[-1]
    lowest = min(measures, key=lambda m: m.ppm)
    highest = max(measures, key=lambda m: m.ppm)

    by_decade: dict[int, list[float]] = {}
    for m in measures:
        by_decade.setdefault(m.year // 10 * 10, []).append(m.ppm)

    # Slope over 10 years, between complete years (12 months) only.
    means = yearly_means(measures)
    complete = sorted(y for y in means if sum(1 for m in measures if m.year == y) == 12)
    slope = None
    if complete and complete[-1] - 10 in means:
        end = complete[-1]
        slope = round((means[end] - means[end - 10]) / 10, 2)

    return Statistics(
        count=len(measures),
        first_month=first.month,
        last_month=last.month,
        first_ppm=first.ppm,
        last_ppm=last.ppm,
        increase_ppm=round(last.ppm - first.ppm, 2),
        increase_pct=round((last.ppm / first.ppm - 1) * 100, 1),
        minimum={"month": lowest.month, "ppm": lowest.ppm},
        maximum={"month": highest.month, "ppm": highest.ppm},
        median_ppm=round(median(m.ppm for m in measures), 2),
        mean_by_decade={
            str(d): round(fmean(v), 2) for d, v in sorted(by_decade.items())
        },
        yearly_increase_10y_ppm=slope,
    )


# DEMO of the guard rail: uncomment the function below, then try to commit. The business logic must
# not depend on a cloud SDK, so ruff (rule TID251) refuses this `import boto3`.
#
# def save_to_s3(statistics: Statistics, bucket: str) -> None:
#     import boto3
#
#     body = str(statistics.to_dict())
#     boto3.client("s3").put_object(Bucket=bucket, Key="co2.json", Body=body)
