import json
import os
from urllib.request import urlopen

import duckdb

URL = "https://pypistats.org/api/packages/duckdb/overall?mirrors=false"


def load(con, database):
    with urlopen(URL, timeout=60) as response:
        days = json.load(response)["data"]
    con.execute(f"CREATE DATABASE IF NOT EXISTS {database}")
    con.execute(
        f"CREATE TABLE IF NOT EXISTS {database}.main.pypi_downloads (date DATE PRIMARY KEY, downloads BIGINT)"
    )
    # The API only covers about 180 days, so upsert to keep older history.
    con.execute(
        f"INSERT OR REPLACE INTO {database}.main.pypi_downloads SELECT unnest(?::DATE[]), unnest(?::BIGINT[])",
        [[d["date"] for d in days], [d["downloads"] for d in days]],
    )
    print(f"Loaded {len(days)} days of duckdb downloads")


def main():
    load(duckdb.connect("md:"), os.environ["TARGET_DATABASE"])


if __name__ == "__main__":
    main()
