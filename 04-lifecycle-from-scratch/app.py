import hashlib
import os
import threading
import time
import uuid

from flask import Flask, jsonify

app = Flask(__name__)

# Every container instance gets its own short id when it starts, so we can SEE how many instances served our customers
INSTANCE = uuid.uuid4().hex[:6]
STARTED = time.time()

# A background task: print one order receipt per second. Each receipt is real CPU work (about 0.1 s of hashing).
# Request-based billing: Cloud Run throttles the CPU between requests, so receipts almost stop.
# Instance-based billing: the CPU stays on, so about one receipt per second keeps coming.
receipts = 0


def print_receipts():
    global receipts
    while True:
        start = time.time()
        data = b"Cloud Cappuccino x1" * 1000
        for _ in range(5000):
            data = hashlib.sha256(data).digest() * 1000
        receipts += 1
        time.sleep(max(0.0, 1 - (time.time() - start)))


threading.Thread(target=print_receipts, daemon=True).start()


@app.route("/")
def home():
    return f"TechTrapture Café is open. Served by instance {INSTANCE}\n"


@app.route("/order")
def order():
    time.sleep(1)          # preparing the coffee takes one second
    return jsonify(instance=INSTANCE, order="Cloud Cappuccino")


@app.route("/status")
def status():
    return jsonify(instance=INSTANCE, up_seconds=round(time.time() - STARTED), receipts_printed=receipts)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
