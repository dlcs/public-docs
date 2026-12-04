"""Shared by the three approaches: OCR results as adjuncts, and the Manifest refresh."""
import json
import time
import requests
from iiif_cs import PRESENTATION_HEADERS, get_iiif_resource
from recipes.ocr_existing_manifest.recipe_settings import manifest_url, OCR_RESULTS

TEXT_PIPELINE = [{"name": "text", "config": {"action": "Index"}}]


def load_ocr_results():
    with open(OCR_RESULTS) as f:
        return json.load(f)


def alto_adjunct(ocr):
    """The adjunct that attaches one page of OCR to its asset."""
    page_label = ocr["label"]["en"][0]
    return {
        "id": "alto.xml",
        "origin": ocr["location"],
        "@type": "Dataset",
        "mediaType": "text/xml",
        "profile": "http://www.loc.gov/standards/alto/v3/alto.xsd",
        "label": {"en": [f"OCR text for {page_label}"]},
        "iiifLink": "seeAlso"
    }


def reprocess_manifest():
    """PROPOSED (iiif-presentation #680) - not available yet.

    Ask the platform to rebuild the Manifest from what it already holds, so the
    new adjuncts appear on its canvases, and run the text pipeline over them.
    Nothing about the Manifest itself is sent: only the pipeline to run.
    """
    etag = get_iiif_resource(manifest_url).headers["ETag"]
    r = requests.post(f"{manifest_url}/reprocess",
                      headers={**PRESENTATION_HEADERS, "If-Match": etag},
                      json={"pipeline": TEXT_PIPELINE})
    print(f"POST {manifest_url}/reprocess")
    print(f"HTTP Status Code: {r.status_code}")
    return r


def wait_for_manifest():
    """Poll the API view until ingest and pipelines have finished."""
    while True:
        body = get_iiif_resource(manifest_url).json()
        ingesting, pipeline = body.get("ingesting"), body.get("pipeline")
        print("ingesting:", json.dumps(ingesting), "| pipeline:",
              pipeline[0]["status"] if pipeline else None)
        if not ingesting and not pipeline:
            return body
        time.sleep(6)
