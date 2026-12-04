"""Step 1: the OCR process - a stand-in for your own.

The process is given one thing: the URL of a Manifest. It needs nothing else
from the platform to do the OCR itself, because it reads the Manifest as
ordinary IIIF Presentation 3:

  - for each Canvas in "items", find the first painted image and its image service;
  - request the image through the IIIF Image API;
  - run OCR on it and produce METS-ALTO (the pluggable part - see ocr.py in the
    searchable-manifest recipe; hOCR would do equally well);
  - save the ALTO somewhere the platform can fetch it from, over HTTP(S) or S3.

Only at the end does it use the platform's extra "paintedResources" property,
to find out which asset each Canvas belongs to. The result is a list of
(canvas, asset, OCR location) that the next steps turn into adjuncts.
"""
import json
import os
import requests
from iiif_cs import get_iiif_resource
from recipes.searchable_manifest.ocr import generate_alto
from recipes.ocr_existing_manifest.recipe_settings import (
    manifest_url, FIXTURE_BASE, OCR_RESULTS)

out_dir = os.path.dirname(OCR_RESULTS)
os.makedirs(out_dir, exist_ok=True)

# The process has API credentials, so it asks for the API view (Show-Extras).
# Everything up to "Match canvases to assets" would work on any public Manifest.
manifest = get_iiif_resource(manifest_url).json()


def first_image_service(canvas):
    """The image service of the first image painted onto the canvas."""
    body = canvas["items"][0]["items"][0]["body"]
    for service in body["service"]:
        if service.get("type") == "ImageService3":
            return service["id"]


ocr_by_canvas = {}
for index, canvas in enumerate(manifest["items"]):
    image_url = f"{first_image_service(canvas)}/full/max/0/default.jpg"
    image_file = os.path.join(out_dir, f"{index + 1:04d}.jpg")
    with open(image_file, "wb") as f:
        f.write(requests.get(image_url).content)

    alto_xml = generate_alto(image_file)
    alto_file = os.path.join(out_dir, f"{index + 1:04d}.xml")
    with open(alto_file, "w", encoding="utf-8") as f:
        f.write(alto_xml)
    print(f"{canvas['id']} -> {os.path.basename(alto_file)} ({alto_xml.count('<String ')} words)")

    # Your process now uploads alto_file to a location the platform can read.
    # This recipe uses copies already published with the documentation site.
    ocr_by_canvas[canvas["id"]] = f"{FIXTURE_BASE}/alto/{index + 1:04d}.xml"

# Match canvases to assets. Each paintedResources entry says which canvas an
# asset is painted on; the process insists on exactly one asset per canvas.
results = []
for canvas_id, location in ocr_by_canvas.items():
    painted = [pr for pr in manifest["paintedResources"]
               if pr["canvasPainting"]["canvasId"] == canvas_id and "asset" in pr]
    if len(painted) != 1:
        raise SystemExit(f"{canvas_id} has {len(painted)} assets - this process needs exactly one")
    results.append({
        "canvasId": canvas_id,
        "label": painted[0]["canvasPainting"]["label"],
        "asset": painted[0]["asset"]["@id"],
        "location": location
    })

with open(OCR_RESULTS, "w") as f:
    json.dump(results, f, indent=2)
print(f"OCR results for {len(results)} canvases written to {OCR_RESULTS}")
