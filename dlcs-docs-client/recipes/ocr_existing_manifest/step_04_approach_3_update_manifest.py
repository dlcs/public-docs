"""Approach 3: do everything through the Manifest, in one update.

GET the Manifest's API view, add the OCR adjunct to each asset inside
"paintedResources", ask for the text pipeline, and PUT the whole thing back.
No calls to the asset API at all.

PROPOSED: today an asset-backed Manifest cannot be PUT back as it was fetched
(iiif-presentation #661) - this script shows the round trip the recipe is
asking for. step_04b does the same job in the form that works today.
"""
from iiif_cs import get_iiif_resource, put_iiif_resource
from recipes.ocr_existing_manifest.adjuncts import (
    load_ocr_results, ocr_for, adjuncts_with_ocr, wait_for_manifest, TEXT_PIPELINE)
from recipes.ocr_existing_manifest.recipe_settings import manifest_url

ocr_by_canvas = {ocr["canvasId"]: ocr for ocr in load_ocr_results()}

# 1. GET the API view, keeping the ETag for the update
r = get_iiif_resource(manifest_url)
manifest, etag = r.json(), r.headers["ETag"]

# 2. Add the adjunct to each painted asset, keeping the adjuncts it already
#    has (the array replaces the asset's adjuncts), and request the text pipeline
for pr in manifest["paintedResources"]:
    pr["asset"]["adjuncts"] = adjuncts_with_ocr(pr["asset"], ocr_for(pr, ocr_by_canvas))
manifest["pipeline"] = TEXT_PIPELINE

# 3. PUT it back, with If-Match
r = put_iiif_resource(manifest_url, manifest, etag=etag)
print(f"Update returned {r.status_code}")
if r.status_code < 300:
    manifest = wait_for_manifest()
    print("finishedPipelines:", manifest.get("finishedPipelines"))
else:
    print(r.json())
