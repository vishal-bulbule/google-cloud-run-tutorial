"""TechTrapture Café load tests.

  python3 load.py customers <url> [count]   send <count> customers at once to /order; show how many instances served them
  python3 load.py first <url>               time one request (run it after the service has been idle)
"""
import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor


def get(url):
    start = time.time()
    with urllib.request.urlopen(url, timeout=120) as resp:
        body = resp.read()
    return time.time() - start, body


def customers(url, count=50):
    print(f"{count} customers arrive at the same time...")
    with ThreadPoolExecutor(max_workers=count) as pool:
        results = list(pool.map(lambda _: get(f"{url}/order"), range(count)))
    instances = {json.loads(body)["instance"] for _, body in results}
    waits = sorted(seconds for seconds, _ in results)
    print(f"Served by {len(instances)} instance(s)")
    print(f"Fastest {waits[0]:.1f} s, slowest {waits[-1]:.1f} s")


def first(url):
    seconds, body = get(url)
    print(f"First request took {seconds:.2f} s")


if __name__ == "__main__":
    mode, url = sys.argv[1], sys.argv[2].rstrip("/")
    if mode == "customers":
        customers(url, int(sys.argv[3]) if len(sys.argv) > 3 else 50)
    else:
        first(url)
