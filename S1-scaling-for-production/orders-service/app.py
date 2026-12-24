"""TechTrapture Cafe orders service: each order takes about one second, like making a coffee."""
import time
import uuid

from flask import Flask, jsonify

app = Flask(__name__)
INSTANCE = uuid.uuid4().hex[:6]   # a new id for every container instance, so we can count them


@app.route("/order")
def order():
    time.sleep(1)                   # the barista makes the coffee
    return jsonify(instance=INSTANCE, order="Cloud Cappuccino")


@app.route("/")
def home():
    return "TechTrapture Cafe orders. Try /order"
