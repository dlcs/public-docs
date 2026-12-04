"""Approach 2: register all the OCR as adjuncts in one batch.

One request to the adjunct queue carries every adjunct; each member names its
asset. The batch can be polled for progress. The batch works today; the final
refresh of the Manifest uses the proposed reprocess operation.
"""
import time
from iiif_cs import post_resource, get_cloud_services_resource, pprint
from recipes.ocr_existing_manifest.adjuncts import (
    load_ocr_results, alto_adjunct, reprocess_manifest, wait_for_manifest)
from recipes.ocr_existing_manifest.recipe_settings import customer

# 1. Build one collection of adjuncts: the same adjunct as approach 1, plus "asset"
ocr_to_add = {
    "@context": "http://www.w3.org/ns/hydra/context.jsonld",
    "@type": "Collection",
    "member": [
        {**alto_adjunct(ocr), "asset": ocr["asset"]}
        for ocr in load_ocr_results()
    ]
}

# 2. Submit it to the adjunct queue - the response is an adjunct batch
adjunct_batch = post_resource(f"/customers/{customer}/adjunctQueue", ocr_to_add).json()
print(f"Adjunct batch created: {adjunct_batch['@id']}")

# 3. Poll the batch until every adjunct has been fetched and stored
while True:
    b = get_cloud_services_resource(adjunct_batch["@id"]).json()
    print(f"completed {b['completed']} of {b['count']}, errors: {b['errors']}")
    if b["completed"] + b["errors"] >= b["count"]:
        break
    time.sleep(3)
pprint(b)

# 4. Refresh the Manifest and index the text (PROPOSED - #680)
reprocess_manifest()
manifest = wait_for_manifest()
print("finishedPipelines:", manifest.get("finishedPipelines"))
