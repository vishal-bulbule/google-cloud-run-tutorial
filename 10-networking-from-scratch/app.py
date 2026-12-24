import json
import os
import urllib.request

from flask import Flask, render_template

app = Flask(__name__)

# the stock list lives on a private VM: only reachable from inside our VPC network
STOCK_URL = os.environ.get("STOCK_URL", "http://10.128.0.20:8080") + "/stock.json"


def todays_stock():
    # three seconds, then give up: the page must still load when the stock service is away
    try:
        with urllib.request.urlopen(STOCK_URL, timeout=3) as resp:
            return json.load(resp), None
    except Exception as err:
        return None, f"Stock service unreachable ({type(err).__name__})"


@app.route("/")
def home():
    stock, problem = todays_stock()
    return render_template("index.html", stock=stock, problem=problem)
