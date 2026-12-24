#!/usr/bin/env python3
"""TechTrapture Café inventory service: runs on a private VM (internal IP only). Standard library only, nothing to install.

  python3 inventory.py      → serves today's stock on port 8080
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

STOCK = {"Coffee beans": "12 kg", "Milk": "40 litres", "Croissants": "60 pieces", "Cold brew": "18 bottles"}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps(STOCK).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)


HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
