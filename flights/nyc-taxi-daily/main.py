import os

import duckdb

SOURCE = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_{month}.parquet"


def load(con, database, month):
    con.execute(f"CREATE DATABASE IF NOT EXISTS {database}")
    con.execute(
        f"""
        CREATE OR REPLACE TABLE {database}.main.daily_trips AS
        SELECT
            tpep_pickup_datetime::DATE AS pickup_date,
            count(*) AS trips,
            round(avg(trip_distance), 2) AS avg_miles
        FROM read_parquet('{SOURCE.format(month=month)}')
        WHERE strftime(tpep_pickup_datetime, '%Y-%m') = '{month}'
        GROUP BY ALL
        ORDER BY pickup_date
        """
    )
    return con.execute(f"SELECT count(*), sum(trips) FROM {database}.main.daily_trips").fetchone()


def main():
    con = duckdb.connect("md:")
    days, trips = load(con, os.environ["TARGET_DATABASE"], os.environ["MONTH"])
    print(f"Loaded {trips:,} taxi trips across {days} days")


if __name__ == "__main__":
    main()
