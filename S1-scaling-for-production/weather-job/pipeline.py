"""TechTrapture Cafe nightly weather report: today's top temperature for our 100 cafe cities.

The weather comes from Open-Meteo (free, no API key). Cloud Run runs this as a job with N tasks:
every task gets its own number (CLOUD_RUN_TASK_INDEX) and takes its share of the cities,
so the tasks can run at the same time.
"""
import csv
import json
import os
import random
import time
import urllib.error
import urllib.request

API = ("https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
       "&daily=temperature_2m_max&timezone=auto&forecast_days=1")


def call_api(url, attempts=6):
    """Free APIs sometimes say "slow down" or time out: wait a little longer each time, then try again."""
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(url, timeout=10) as resp:
                return json.load(resp)
        except (urllib.error.URLError, TimeoutError):
            if attempt == attempts - 1:
                raise
            time.sleep(2 ** attempt + random.random())   # 1, 2, 4, 8 seconds, plus a little jitter


TASK_INDEX = int(os.environ.get("CLOUD_RUN_TASK_INDEX", 0))
TASK_COUNT = int(os.environ.get("CLOUD_RUN_TASK_COUNT", 1))


def main():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cities.csv")) as f:
        cities = list(csv.DictReader(f))
    mine = cities[TASK_INDEX::TASK_COUNT]
    start = time.time()
    for city in mine:
        daily = call_api(API.format(lat=city["lat"], lon=city["lon"]))["daily"]
        print(f"{city['city']}: {daily['temperature_2m_max'][0]} C")
    print(f"Task {TASK_INDEX + 1} of {TASK_COUNT} done: {len(mine)} cities in {time.time() - start:.1f} s")


if __name__ == "__main__":
    main()
