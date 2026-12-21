import json
import os
from urllib.parse import urlencode
from urllib.request import urlopen

import duckdb

DUCKS = {
    "Mallard": "Anas platyrhynchos",
    "Mandarin duck": "Aix galericulata",
    "Wood duck": "Aix sponsa",
    "American wigeon": "Mareca americana",
}


def sightings_by_country(scientific_name, year):
    """Count GBIF sightings of one species in each country."""
    params = {"scientificName": scientific_name, "year": year, "facet": "country", "facetLimit": 300, "limit": 0}
    with urlopen(f"https://api.gbif.org/v1/occurrence/search?{urlencode(params)}", timeout=60) as response:
        facets = json.load(response)["facets"]
    return [(c["name"], c["count"]) for facet in facets for c in facet["counts"]]


def load(con, database, year):
    con.execute(f"CREATE DATABASE IF NOT EXISTS {database}")
    con.execute(
        f"CREATE OR REPLACE TABLE {database}.main.duck_sightings "
        "(duck VARCHAR, country VARCHAR, year INTEGER, sightings BIGINT)"
    )
    for duck, scientific_name in DUCKS.items():
        rows = [(duck, country, year, n) for country, n in sightings_by_country(scientific_name, year)]
        con.executemany(f"INSERT INTO {database}.main.duck_sightings VALUES (?, ?, ?, ?)", rows)
        print(f"{duck}: {sum(row[3] for row in rows):,} sightings in {len(rows)} countries")


def main():
    load(duckdb.connect("md:"), os.environ["TARGET_DATABASE"], int(os.environ["YEAR"]))


if __name__ == "__main__":
    main()
