"""TechTrapture Cafe weather report: today's temperature for our 100 cafe cities.

The weather comes from Open-Meteo (free, no API key). One JSON file per city goes to OUTPUT:
a Cloud Storage folder (gs://bucket/folder) or, when testing on the laptop, a local folder.
Cloud Run gives every task of a job its own number (CLOUD_RUN_TASK_INDEX) and the task count,
so each task takes its own share of the cities.
"""
import csv
import json
import os
import random
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

API = ("https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
       "&daily=temperature_2m_max,temperature_2m_min&timezone=auto&forecast_days=1")
TASK_INDEX = int(os.environ.get("CLOUD_RUN_TASK_INDEX", 0))
TASK_COUNT = int(os.environ.get("CLOUD_RUN_TASK_COUNT", 1))
CONCURRENCY = int(os.environ.get("CONCURRENCY", 1))
OUTPUT = os.environ.get("OUTPUT", "output")


def call_api(url, attempts=6):
    # free APIs sometimes say "slow down" (429) or time out: wait longer each time, then try again
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(url, timeout=10) as resp:
                return json.load(resp)
        except (urllib.error.URLError, TimeoutError):
            if attempt == attempts - 1:
                raise
            time.sleep(2 ** attempt + random.random())


def save(row):
    name = row["city"].replace(" ", "_") + ".json"
    if OUTPUT.startswith("gs://"):
        from google.cloud import storage
        bucket, _, folder = OUTPUT[5:].partition("/")
        storage.Client().bucket(bucket).blob(f"{folder}/{name}").upload_from_string(json.dumps(row))
    else:
        os.makedirs(OUTPUT, exist_ok=True)
        with open(os.path.join(OUTPUT, name), "w") as f:
            json.dump(row, f)


def process(city):
    daily = call_api(API.format(lat=city["lat"], lon=city["lon"]))["daily"]
    row = {"city": city["city"], "max_c": daily["temperature_2m_max"][0], "min_c": daily["temperature_2m_min"][0]}
    save(row)
    return row


def main():
    with open("cities.csv") as f:
        cities = list(csv.DictReader(f))
    mine = cities[TASK_INDEX::TASK_COUNT]
    print(f"Task {TASK_INDEX + 1} of {TASK_COUNT}: {len(mine)} cities, {CONCURRENCY} at a time")
    start = time.time()
    with ThreadPoolExecutor(max_workers=CONCURRENCY) as pool:
        list(pool.map(process, mine))
    print(f"Task {TASK_INDEX + 1} of {TASK_COUNT} done: {len(mine)} cities in {time.time() - start:.1f} s")


main()
