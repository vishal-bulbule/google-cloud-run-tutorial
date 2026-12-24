"""TechTrapture Cafe order tracker: one long-lived process on a Cloud Run instance.

It keeps today's orders in memory and in a file on the instance's local disk (/tmp/orders.txt).
Stop the instance and both are gone: the local disk lives in memory too.
  GET  /              what this instance knows: its id, how long it has been up, the orders
  POST /order?item=   take an order
"""
import json
import os
import time
import uuid
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

INSTANCE = uuid.uuid4().hex[:6]
STARTED = time.time()
FILE = "/tmp/orders.txt"
orders = []


class Tracker(BaseHTTPRequestHandler):
    def reply(self, data):
        body = (json.dumps(data, indent=1) + "\n").encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        on_disk = open(FILE).read().splitlines() if os.path.exists(FILE) else []
        self.reply({"instance": INSTANCE, "up_minutes": round((time.time() - STARTED) / 60, 1),
                    "orders_in_memory": orders, "orders_on_disk": on_disk})

    def do_POST(self):
        item = parse_qs(urlparse(self.path).query).get("item", ["Cloud Cappuccino"])[0]
        orders.append(item)
        with open(FILE, "a") as f:
            f.write(item + "\n")
        self.reply({"instance": INSTANCE, "ordered": item, "orders_today": len(orders)})

    def log_message(self, *args):
        pass


PORT = int(os.environ.get("PORT", 8080))
print(f"Order tracker {INSTANCE} open on port {PORT}", flush=True)
HTTPServer(("", PORT), Tracker).serve_forever()
