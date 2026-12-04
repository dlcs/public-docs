"""The Manifest refresh as it has to be done today, after approach 1 or 2.

Until the reprocess operation exists (iiif-presentation #680), the only way to
make a Manifest pick up adjuncts added to its assets is to save it again:
canvases as empty placeholders, each "paintedResources" entry reduced to the
asset and its canvas, plus the pipeline. Note that "adjuncts" is NOT sent - the
adjuncts already exist on the assets, and leaving the property out leaves them
alone. It assumes every painted resource is a platform asset.
"""
from iiif_cs import get_iiif_resource, put_iiif_resource
from recipes.ocr_existing_manifest.adjuncts import cut_down, wait_for_manifest, TEXT_PIPELINE
from recipes.ocr_existing_manifest.recipe_settings import manifest_url

r = get_iiif_resource(manifest_url)
manifest, etag = r.json(), r.headers["ETag"]

manifest["items"] = [{"id": canvas["id"], "type": "Canvas"} for canvas in manifest["items"]]
manifest["paintedResources"] = [cut_down(pr) for pr in manifest["paintedResources"]]
manifest["pipeline"] = TEXT_PIPELINE

r = put_iiif_resource(manifest_url, manifest, etag=etag)
print(f"Update returned {r.status_code}")
if r.status_code >= 300:
    raise SystemExit(r.text)
manifest = wait_for_manifest()
print("finishedPipelines:", manifest.get("finishedPipelines"))
