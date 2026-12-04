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


def ocr_for(painted_resource, ocr_by_canvas):
    """The OCR result for a paintedResources entry. Stops if there is none:
    the results are keyed by canvas id, and go stale if the Manifest is recreated."""
    canvas_id = painted_resource["canvasPainting"]["canvasId"]
    if canvas_id not in ocr_by_canvas:
        raise SystemExit(f"No OCR result for {canvas_id} - run step 1 again for this Manifest")
    return ocr_by_canvas[canvas_id]


def adjuncts_with_ocr(asset, ocr, keep=lambda adjunct: adjunct):
    """The asset's adjuncts with the OCR adjunct added.

    The "adjuncts" array sent with a Manifest REPLACES the asset's adjuncts: any
    adjunct left out is deleted. So keep the ones the asset already has (apart
    from an earlier alto.xml, which the new one supersedes)."""
    existing = [keep(a) for a in asset.get("adjuncts") or [] if a["id"] != "alto.xml"]
    return existing + [alto_adjunct(ocr)]


WRITABLE = ["id", "origin", "externalId", "@type", "mediaType", "profile", "label",
            "language", "iiifLink", "motivation", "provides"]


def writable(adjunct):
    """An adjunct from an API response, cut down to the properties you can send.
    A platform-hosted adjunct is identified by its origin, not its externalId."""
    cut = {k: adjunct[k] for k in WRITABLE if adjunct.get(k) is not None}
    if "origin" in cut:
        cut.pop("externalId", None)
    return cut


CANVAS_PAINTING = ["canvasId", "canvasOrder", "choiceOrder", "label", "canvasLabel", "target"]


def cut_down(painted_resource, adjuncts=None):
    """A paintedResources entry reduced to what an update accepts today: the
    asset's id and space, and the canvasPainting properties that place it.
    Only for entries that are platform assets."""
    asset = {"id": painted_resource["asset"]["id"], "space": painted_resource["asset"]["space"]}
    if adjuncts is not None:
        asset["adjuncts"] = adjuncts
    canvas_painting = painted_resource["canvasPainting"]
    return {
        "asset": asset,
        "canvasPainting": {k: canvas_painting[k] for k in CANVAS_PAINTING if k in canvas_painting}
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
    if r.status_code >= 300:
        raise SystemExit("reprocess is not available yet. The adjuncts are registered; "
                         "to refresh the Manifest today, run refresh_today.")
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
