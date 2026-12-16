"""Business logic of the demo: statistics on atmospheric CO2 concentration.

Pure Python, standard library only, no cloud SDK.
- `analysis`   : pure computations (CSV text in, statistics out)
- `parameters` : validation of the request parameters
- `source`     : file download (urllib), the only I/O of the business logic
- `service`    : chains the three; this is what the adapters (src/providers/) call
"""

from application.analysis import Statistics, analyze, describe
from application.parameters import InvalidParameters, Parameters, validate_parameters
from application.service import compute_statistics, describe_file
from application.source import CO2_URL, SourceUnavailable, download

__all__ = [
    "CO2_URL",
    "InvalidParameters",
    "Parameters",
    "SourceUnavailable",
    "Statistics",
    "analyze",
    "compute_statistics",
    "describe",
    "describe_file",
    "download",
    "validate_parameters",
]
