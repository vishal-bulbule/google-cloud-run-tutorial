"""TechTrapture Café menu writer: ask our own model (on a Cloud Run GPU) to describe each dish.

  python3 writer.py <service-url>
"""
import json
import subprocess
import sys
import time
import urllib.request

MENU = ["Cloud Cappuccino", "Serverless Latte", "Cold Start Brew", "Container Croissant"]
url = sys.argv[1].rstrip("/")
# the service is private: send our Google identity token with every request
token = subprocess.run(["gcloud", "auth", "print-identity-token"], capture_output=True, text=True).stdout.strip()

for dish in MENU:
    body = json.dumps({"model": "gemma3:1b", "stream": False,
                       "prompt": f"Write one short, tempting menu line (max 20 words) for a cafe dish called '{dish}'."}).encode()
    req = urllib.request.Request(f"{url}/api/generate", data=body, headers={"Content-Type": "application/json",
                                                                             "Authorization": f"Bearer {token}"})
    start = time.time()
    with urllib.request.urlopen(req, timeout=300) as resp:
        answer = json.load(resp)["response"].strip()
    print(f"{dish} ({time.time() - start:.1f} s): {answer}\n")
