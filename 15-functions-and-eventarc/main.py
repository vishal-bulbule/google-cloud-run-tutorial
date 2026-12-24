"""TechTrapture Café functions.

make_thumbnail: the owner uploads a menu photo to  gs://<bucket>/menu/  → we save a small copy to  thumbnails/
new_order:      a new order arrives on Pub/Sub → we log it (in a real café: print a kitchen ticket)
"""
import base64
import io

import functions_framework
from google.cloud import storage
from PIL import Image


@functions_framework.cloud_event
def make_thumbnail(event):
    bucket_name, name = event.data["bucket"], event.data["name"]
    if not name.startswith("menu/"):          # only photos in menu/, so our own thumbnails never trigger us again
        return
    bucket = storage.Client().bucket(bucket_name)
    image = Image.open(io.BytesIO(bucket.blob(name).download_as_bytes()))
    image.thumbnail((300, 300))
    out = io.BytesIO()
    image.convert("RGB").save(out, format="JPEG", quality=85)
    target = "thumbnails/" + name.split("/", 1)[1]
    bucket.blob(target).upload_from_string(out.getvalue(), content_type="image/jpeg")
    print(f"Thumbnail ready: gs://{bucket_name}/{target} ({image.width}x{image.height})")


@functions_framework.cloud_event
def new_order(event):
    order = base64.b64decode(event.data["message"]["data"]).decode()
    print(f"New order for the kitchen: {order}")
