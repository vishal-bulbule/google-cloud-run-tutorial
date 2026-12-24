"""TechTrapture Cafe menu photos: the owner uploads a photo to gs://<bucket>/menu/ and we save a small copy in thumbnails/.

A Cloud Run function: a normal Cloud Run service whose entry point is this one function.
Eventarc calls it with a CloudEvent every time a file lands in the bucket.
"""
import io

import functions_framework
from google.cloud import storage
from PIL import Image


@functions_framework.cloud_event
def make_thumbnail(event):
    bucket_name, name = event.data["bucket"], event.data["name"]
    # only photos in menu/ : our own thumbnails (saved in thumbnails/) must not trigger us again
    if not name.startswith("menu/"):
        return
    bucket = storage.Client().bucket(bucket_name)
    image = Image.open(io.BytesIO(bucket.blob(name).download_as_bytes()))
    image.thumbnail((300, 300))
    out = io.BytesIO()
    image.convert("RGB").save(out, format="JPEG", quality=85)
    target = "thumbnails/" + name.split("/", 1)[1]
    bucket.blob(target).upload_from_string(out.getvalue(), content_type="image/jpeg")
    print(f"Thumbnail ready: gs://{bucket_name}/{target} ({image.width}x{image.height})")
