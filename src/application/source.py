"""Download of the source file. Standard library (urllib): nothing specific to any cloud."""

import urllib.error
import urllib.request

# Monthly CO2 concentration measured at Mauna Loa (NOAA), republished as CSV by the open source
# "datasets" project on GitHub. About 40 KB, one row per month since March 1958.
CO2_URL = "https://raw.githubusercontent.com/datasets/co2-ppm/main/data/co2-mm-mlo.csv"

MAX_SIZE = 5 * 1024 * 1024  # 5 MB: guard against an unexpected file
TIMEOUT = 10  # seconds


class SourceUnavailable(RuntimeError):
    """The file could not be downloaded (network, HTTP error, size)."""


def download(url: str = CO2_URL) -> str:
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT) as response:
            content = response.read(MAX_SIZE + 1)
    except (urllib.error.URLError, TimeoutError) as exc:
        raise SourceUnavailable(f"download failed: {exc}") from exc
    if len(content) > MAX_SIZE:
        raise SourceUnavailable("file too large")
    return content.decode("utf-8")
