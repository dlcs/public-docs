"""Step 0: the starting point - a Manifest of platform assets with no OCR.

This is not part of the OCR workflow: it builds the Manifest that the OCR
process is later pointed at. It is re-runnable, and puts everything back to
the "no OCR yet" state so that you can try each of the three approaches.
"""
import time
from iiif_cs import (post_resource, get_cloud_services_resource,
                     get_iiif_resource, put_iiif_resource, delete_iiif_resource)
from recipes.ocr_existing_manifest.recipe_settings import (
    customer, space, PAGES, FIXTURE_BASE, asset_id_prefix,
    manifest_slug, manifest_path, presentation_host)

# 1. Register any of the page images that are not already assets (one batch)
missing = [
    page for page in PAGES
    if get_cloud_services_resource(
        f"/customers/{customer}/spaces/{space}/images/{asset_id_prefix}_{page}").status_code != 200
]
if missing:
    members = [
        {
            "id": f"{asset_id_prefix}_{page}",
            "space": space,
            "origin": f"{FIXTURE_BASE}/{page}.jpg",
            "mediaType": "image/jpeg",
            "string1": asset_id_prefix,
            "number1": int(page),
        }
        for page in missing
    ]
    batch = post_resource(f"/customers/{customer}/queue", {"member": members}).json()
    while True:
        b = get_cloud_services_resource(batch["@id"]).json()
        print(f"completed {b['completed']} of {b['count']}, errors: {b['errors']}")
        if b["completed"] + b["errors"] >= b["count"]:
            break
        time.sleep(5)
    if b["errors"]:
        raise SystemExit(f"{b['errors']} of the images failed to register - see {batch['@id']}")

# 2. Remove any OCR adjuncts left by a previous run of this recipe
post_resource(f"/customers/{customer}/deleteAdjuncts", {
    "@context": "http://www.w3.org/ns/hydra/context.jsonld",
    "@type": "Collection",
    "member": [
        {"id": f"{customer}/{space}/{asset_id_prefix}_{page}", "adjunct": ["alto.xml"]}
        for page in PAGES
    ]
})   # 204, or 400 if there were none to delete

# 3. (Re)create the Manifest from the assets: no adjuncts, no pipeline
r = get_iiif_resource(manifest_path)
if r.status_code == 200:
    delete_iiif_resource(manifest_path, r.headers["ETag"])

r = put_iiif_resource(manifest_path, {
    "type": "Manifest",
    "label": {"en": ["The energy index (no OCR yet)"]},
    "slug": manifest_slug,
    "parent": f"{presentation_host}/{customer}/collections/root",
    "paintedResources": [
        {
            "asset": {"id": f"{asset_id_prefix}_{page}", "space": space},
            "canvasPainting": {
                "canvasOrder": int(page) - 1,
                "label": {"en": [f"Page {int(page)}"]}
            }
        }
        for page in PAGES
    ]
})
print(f"Manifest created: {r.status_code}")
if r.status_code >= 300:
    raise SystemExit(r.text)
print("Public manifest:", r.json()["publicId"])
