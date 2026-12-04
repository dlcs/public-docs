"""Shared values for the OCR-for-an-existing-manifest recipe steps."""
import os
import settings

customer = settings.IIIF_CS_CUSTOMER_ID
space = settings.docs_space_id
presentation_host = settings.IIIF_CS_PRESENTATION_HOST

# The same eight fixture pages as the searchable-manifest recipe (Wellcome
# Collection b3343136x, "The energy index"), registered here as a separate set
# of assets so that this recipe starts from a Manifest with no OCR at all.
PAGES = [f"{n:04d}" for n in range(1, 9)]
FIXTURE_BASE = os.environ.get(
    "RECIPE_FIXTURE_BASE",
    "https://dlcs.github.io/public-docs/doc_fixtures/recipes/energy-index")

asset_id_prefix = "ocr-recipe"
manifest_slug = "ocr-recipe"
manifest_path = f"/{customer}/manifests/{manifest_slug}"
manifest_url = f"{presentation_host}{manifest_path}"

# Where the OCR process leaves its results for the later steps
OCR_RESULTS = os.path.join(os.path.dirname(__file__), "out", "ocr_results.json")
