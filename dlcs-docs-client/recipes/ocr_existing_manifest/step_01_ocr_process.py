"""Step 1: the OCR process - a stand-in for your own.

The process is given one thing: the URL of a Manifest. It needs nothing else
from the platform to do the OCR itself, because it reads the Manifest as
ordinary IIIF Presentation 3:

  - for each Canvas in "items", find the first painted image and its image service;
  - request the image through the IIIF Image API;
  - run OCR on it and produce METS-ALTO (the pluggable part - see ocr.py in the
    searchable-manifest recipe; hOCR would do equally well);
  - save the ALTO somewhere the platform can fetch it from, over HTTP(S) or S3.

The platform's extra "paintedResources" property is used for one thing: to
find out which asset each Canvas belongs to. The process checks that up front,
so that it does not OCR a Manifest it cannot hand results back for. The result
is a list of (canvas, asset, OCR location) that the next steps turn into adjuncts.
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
manifest = get_iiif_resource(manifest_url).json()


def asset_for(canvas):
    """The one platform asset painted on this canvas, from "paintedResources".

    Each entry names its canvas in canvasPainting.canvasId. A canvas that came
    with its own id (a Manifest authored elsewhere) keeps that id in "items",
    and the entry records it as canvasOriginalId - so match on either."""
    painted = [
        pr for pr in manifest["paintedResources"]
        if canvas["id"] in (pr["canvasPainting"].get("canvasId"),
                            pr["canvasPainting"].get("canvasOriginalId"))
    ]
    if len(painted) != 1 or "asset" not in painted[0]:
        raise SystemExit(f"{canvas['id']} does not have exactly one platform asset - "
                         "this process cannot handle this Manifest")
    return painted[0]


def first_image_service(canvas):
    """The image service of the first image painted onto the canvas."""
    body = canvas["items"][0]["items"][0]["body"]
    services = body["service"]
    v3 = [s["id"] for s in services if s.get("type") == "ImageService3"]
    v2 = [s["@id"] for s in services if s.get("@type") == "ImageService2"]
    return (v3 + v2)[0]


# Check first, before any OCR is paid for: exactly one asset per canvas
painted_by_canvas = {canvas["id"]: asset_for(canvas) for canvas in manifest["items"]}

# From here to the end of the loop is plain IIIF: it would work on any Manifest
results = []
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
    location = f"{FIXTURE_BASE}/alto/{index + 1:04d}.xml"

    painted = painted_by_canvas[canvas["id"]]
    results.append({
        "canvasId": painted["canvasPainting"]["canvasId"],
        "label": painted["canvasPainting"].get("label") or canvas.get("label") or {"en": [f"canvas {index + 1}"]},
        "asset": painted["asset"]["@id"],
        "location": location
    })

with open(OCR_RESULTS, "w") as f:
    json.dump(results, f, indent=2)
print(f"OCR results for {len(results)} canvases written to {OCR_RESULTS}")
