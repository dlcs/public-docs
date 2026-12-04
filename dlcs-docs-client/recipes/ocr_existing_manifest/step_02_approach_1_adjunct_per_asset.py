"""Approach 1: register each page of OCR as an adjunct, one asset at a time.

The adjunct requests work today. The final step - telling the Manifest to pick
up the new adjuncts - uses the proposed reprocess operation.
"""
import time
from iiif_cs import post_resource, get_cloud_services_resource
from recipes.ocr_existing_manifest.adjuncts import (
    load_ocr_results, alto_adjunct, reprocess_manifest, wait_for_manifest)

ocr_results = load_ocr_results()

# 1. One POST per asset, to the asset's own adjuncts collection
for ocr in ocr_results:
    r = post_resource(f"{ocr['asset']}/adjuncts", alto_adjunct(ocr))
    print(f"{ocr['asset']} -> {r.status_code}")

# 2. The platform fetches each ALTO file from its origin; wait until it has
for ocr in ocr_results:
    while get_cloud_services_resource(f"{ocr['asset']}/adjuncts/alto.xml").json()["ingesting"]:
        time.sleep(2)

# 3. Refresh the Manifest and index the text (PROPOSED - #680)
reprocess_manifest()
manifest = wait_for_manifest()
print("finishedPipelines:", manifest.get("finishedPipelines"))
