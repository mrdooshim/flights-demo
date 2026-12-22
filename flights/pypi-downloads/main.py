import json
import os
from urllib.request import urlopen

import duckdb


def daily_downloads(package):
    """Get daily PyPI downloads of one package, excluding mirrors, for about the last 180 days."""
    with urlopen(f"https://pypistats.org/api/packages/{package}/overall?mirrors=false", timeout=60) as response:
        days = json.load(response)["data"]
    return [(day["date"], day["downloads"]) for day in days]


def load(con, database, package):
    rows = daily_downloads(package)
    if not rows:
        raise RuntimeError(f"PyPI Stats returned no downloads for {package}")
    dates, downloads = zip(*rows)
    con.execute(f"CREATE DATABASE IF NOT EXISTS {database}")
    con.execute(
        f"CREATE TABLE IF NOT EXISTS {database}.main.pypi_downloads "
        "(package VARCHAR, date DATE, downloads BIGINT, PRIMARY KEY (package, date))"
    )
    # Upsert so days older than the API's 180-day window stay in the table.
    con.execute(
        f"INSERT OR REPLACE INTO {database}.main.pypi_downloads "
        "SELECT ?, unnest(?::DATE[]), unnest(?::BIGINT[])",
        [package, list(dates), list(downloads)],
    )
    print(f"{package}: {sum(downloads):,} downloads from {min(dates)} to {max(dates)}")


def main():
    load(duckdb.connect("md:"), os.environ["TARGET_DATABASE"], os.environ["PACKAGE"])


if __name__ == "__main__":
    main()
