"""Send many customers to the cafe at the same moment, then count how many instances served them.

  python3 load.py <service-url> [customers]
"""
import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor


def order(url):
    start = time.time()
    with urllib.request.urlopen(f"{url}/order", timeout=120) as resp:
        instance = json.load(resp)["instance"]
    return instance, time.time() - start


url = sys.argv[1].rstrip("/")
count = int(sys.argv[2]) if len(sys.argv) > 2 else 100
print(f"{count} customers arrive at the same time...")
with ThreadPoolExecutor(max_workers=count) as pool:
    results = list(pool.map(lambda _: order(url), range(count)))
instances = {instance for instance, _ in results}
waits = sorted(seconds for _, seconds in results)
print(f"Served by {len(instances)} instance(s)")
print(f"Fastest {waits[0]:.1f} s, slowest {waits[-1]:.1f} s")
