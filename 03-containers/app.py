import os

from flask import Flask, render_template

app = Flask(__name__)

MENU = [
    {"name": "Cloud Cappuccino", "price": 3.50, "note": "Our bestseller"},
    {"name": "Serverless Latte", "price": 4.00, "note": "Scales to any size"},
    {"name": "Cold Start Brew", "price": 3.80, "note": "Worth the wait"},
    {"name": "Container Croissant", "price": 2.90, "note": "Baked fresh every morning"},
]


@app.route("/")
def home():
    return render_template("index.html", menu=MENU)


if __name__ == "__main__":
    # Cloud Run tells the app which port to listen on through $PORT
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
