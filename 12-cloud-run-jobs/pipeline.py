"""TechTrapture Café: daily weather report for our 100 café cities.

A small data pipeline: extract today's weather from a public API (Open-Meteo, no key needed),
save one JSON file per city to Cloud Storage, and append the rows to a BigQuery table.

The same script runs three ways:
  - one task, cities one by one           (CONCURRENCY=1, 1 task)
  - one task, many cities at once         (CONCURRENCY=10)            ← concurrency
  - many tasks, each takes its own slice  (--tasks=10 in Cloud Run)   ← parallelism

Settings (environment variables):
  OUTPUT       where files go: gs://bucket/folder, or a local folder (default: ./output)
  BQ_TABLE     optional BigQuery table, e.g. <project-id>.cafe.weather
  CONCURRENCY  cities fetched at the same time inside one task (default: 1)
Cloud Run sets CLOUD_RUN_TASK_INDEX and CLOUD_RUN_TASK_COUNT for every task.
"""
import csv
import datetime
import json
import os
import random
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

API = ("https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
       "&daily=temperature_2m_max,temperature_2m_min,precipitation_sum&timezone=auto&forecast_days=1")

TASK_INDEX = int(os.environ.get("CLOUD_RUN_TASK_INDEX", 0))
TASK_COUNT = int(os.environ.get("CLOUD_RUN_TASK_COUNT", 1))
CONCURRENCY = int(os.environ.get("CONCURRENCY", 1))
OUTPUT = os.environ.get("OUTPUT", "output")
BQ_TABLE = os.environ.get("BQ_TABLE")
TODAY = datetime.date.today().isoformat()


def call_api(url, attempts=6):
    """Public APIs limit how fast you can call them (HTTP 429). Wait a little longer each time and retry."""
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(url, timeout=10) as resp:
                return json.load(resp)
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as err:
            if attempt == attempts - 1 or (isinstance(err, urllib.error.HTTPError) and err.code not in (429, 500, 502, 503)):
                raise
            time.sleep(2 ** attempt + random.random())   # 1, 2, 4, 8 s (+ jitter, so retries do not arrive together)


def extract(city):
    """Call the weather API for one city and return one clean row."""
    daily = call_api(API.format(lat=city["lat"], lon=city["lon"]))["daily"]
    return {
        "date": TODAY,
        "city": city["city"],
        "temp_max_c": daily["temperature_2m_max"][0],
        "temp_min_c": daily["temperature_2m_min"][0],
        "rain_mm": daily["precipitation_sum"][0],
        "suggestion": "Cold Start Brew" if daily["temperature_2m_max"][0] >= 28 else "Cloud Cappuccino",
    }


def save(row):
    """Write one JSON file per city: to Cloud Storage, or to a local folder when testing."""
    name = f"{TODAY}/{row['city'].replace(' ', '_')}.json"
    if OUTPUT.startswith("gs://"):
        from google.cloud import storage
        bucket, _, folder = OUTPUT[5:].partition("/")
        storage.Client().bucket(bucket).blob(f"{folder}/{name}".lstrip("/")).upload_from_string(json.dumps(row))
    else:
        os.makedirs(os.path.join(OUTPUT, TODAY), exist_ok=True)
        with open(os.path.join(OUTPUT, name), "w") as f:
            json.dump(row, f)


def process(city):
    row = extract(city)
    save(row)
    return row


def main():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cities.csv")) as f:
        cities = list(csv.DictReader(f))
    mine = cities[TASK_INDEX::TASK_COUNT]          # this task's share: every Nth city
    print(f"Task {TASK_INDEX + 1} of {TASK_COUNT}: {len(mine)} cities, {CONCURRENCY} at a time")

    start = time.time()
    with ThreadPoolExecutor(max_workers=CONCURRENCY) as pool:
        rows = list(pool.map(process, mine))

    if BQ_TABLE:
        from google.cloud import bigquery
        bigquery.Client().load_table_from_json(rows, BQ_TABLE, job_config=bigquery.LoadJobConfig(
            write_disposition="WRITE_APPEND", autodetect=True)).result()
        print(f"Loaded {len(rows)} rows into {BQ_TABLE}")

    print(f"Task {TASK_INDEX + 1} done: {len(rows)} cities in {time.time() - start:.1f} s")


if __name__ == "__main__":
    main()
