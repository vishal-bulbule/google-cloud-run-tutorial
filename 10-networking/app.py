import json
import os
import urllib.request

from flask import Flask, render_template

app = Flask(__name__)

# The inventory service lives on a private VM: only reachable from inside our VPC network
INVENTORY_URL = os.environ.get("INVENTORY_URL", "http://10.128.0.10:8080")


def todays_stock():
    try:
        with urllib.request.urlopen(INVENTORY_URL, timeout=3) as resp:
            return json.load(resp), None
    except Exception as err:
        return None, f"Stock service unreachable ({type(err).__name__})"


@app.route("/")
def home():
    stock, problem = todays_stock()
    return render_template("index.html", stock=stock, problem=problem)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
