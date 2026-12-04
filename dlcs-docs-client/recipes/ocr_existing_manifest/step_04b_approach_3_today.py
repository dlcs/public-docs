"""Approach 3 as it has to be written today.

The same single update as step_04, but the body is cut down before the PUT:
canvases become empty placeholders (just id and type), and each
"paintedResources" entry carries only what identifies the asset and its canvas,
with the asset's existing adjuncts cut down to the properties that can be sent.
Anything else you had on the canvases would have to be put back by hand, which
is why this is a workaround and not the recipe. It assumes every painted
resource is a platform asset.
"""
from iiif_cs import get_iiif_resource, put_iiif_resource
from recipes.ocr_existing_manifest.adjuncts import (
    load_ocr_results, ocr_for, adjuncts_with_ocr, writable, cut_down,
    wait_for_manifest, TEXT_PIPELINE)
from recipes.ocr_existing_manifest.recipe_settings import manifest_url

ocr_by_canvas = {ocr["canvasId"]: ocr for ocr in load_ocr_results()}

r = get_iiif_resource(manifest_url)
manifest, etag = r.json(), r.headers["ETag"]

manifest["items"] = [{"id": canvas["id"], "type": "Canvas"} for canvas in manifest["items"]]
manifest["paintedResources"] = [
    cut_down(pr, adjuncts=adjuncts_with_ocr(pr["asset"], ocr_for(pr, ocr_by_canvas), keep=writable))
    for pr in manifest["paintedResources"]
]
manifest["pipeline"] = TEXT_PIPELINE

r = put_iiif_resource(manifest_url, manifest, etag=etag)
print(f"Update returned {r.status_code}")
if r.status_code >= 300:
    raise SystemExit(r.text)
manifest = wait_for_manifest()
print("finishedPipelines:", manifest.get("finishedPipelines"))
