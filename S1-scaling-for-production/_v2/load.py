"""TechTrapture Café load tests.

  python3 load.py customers <url> [count]   send <count> customers at once to /order; show how many instances served them
  python3 load.py coldstart <url> <service> [runs]
                                            force a fresh revision each run, then time the very first request
"""
import json
import statistics
import subprocess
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


def coldstart(url, service, runs=5):
    times = []
    for run in range(1, runs + 1):
        # a new revision has no warm instances: the next request is a cold start (unless min instances keeps one ready)
        subprocess.run(["gcloud", "run", "services", "update", service, "--update-env-vars", f"RUN={run}-{time.time():.0f}",
                        "--quiet"], check=True, capture_output=True)
        seconds, _ = get(url)
        times.append(seconds)
        print(f"Run {run}: first request took {seconds:.2f} s")
    print(f"min {min(times):.2f} s · median {statistics.median(times):.2f} s · max {max(times):.2f} s")


if __name__ == "__main__":
    mode, url = sys.argv[1], sys.argv[2].rstrip("/")
    if mode == "customers":
        customers(url, int(sys.argv[3]) if len(sys.argv) > 3 else 50)
    else:
        coldstart(url, sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 5)
