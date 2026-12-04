# Recipe: adding OCR to an existing Manifest (PROVISIONAL)

The code for the [OCR for an existing Manifest recipe](https://dlcs.github.io/public-docs/recipes/ocr-for-existing-manifest/).

**This recipe is a draft and parts of it do not work yet.** It exists to help settle
the shape of the API. Scripts are marked below.

Run each step from the `dlcs-docs-client` directory:

```
python -m recipes.ocr_existing_manifest.step_00_starting_point                # works today
python -m recipes.ocr_existing_manifest.step_01_ocr_process                   # works today
python -m recipes.ocr_existing_manifest.step_02_approach_1_adjunct_per_asset  # adjuncts work; reprocess is proposed
python -m recipes.ocr_existing_manifest.step_03_approach_2_adjunct_batch      # batch works; reprocess is proposed
python -m recipes.ocr_existing_manifest.step_04_approach_3_update_manifest    # proposed - returns 400 today
python -m recipes.ocr_existing_manifest.step_04b_approach_3_today             # works today
python -m recipes.ocr_existing_manifest.refresh_today                         # works today
```

- Steps 2, 3 and 4 are three alternative ways to do the same job. Run step 0 and
  then step 1 again before trying another one: step 0 recreates the Manifest,
  which gives its canvases new ids, and step 1 records results by canvas id.
- `reprocess` is proposed in iiif-presentation #680. Until it exists, run
  `refresh_today` after step 2 or step 3 to make the Manifest pick up the adjuncts.
- Saving a Manifest's API view back unchanged (step 4) is the subject of
  iiif-presentation #661.
- The `adjuncts` array sent with a Manifest (steps 4 and 4b) REPLACES each asset's
  adjuncts. Both scripts keep the adjuncts an asset already has; do the same in
  your own code, or they will be deleted.
- The scripts assume every painted resource in the Manifest is a platform asset.

Step 1 needs **Tesseract**, as in the searchable-manifest recipe (it reuses that
recipe's `ocr.py`; see its README for installation). Step 1 writes the page
images, the ALTO it generates and `ocr_results.json` to `out/`.

The fixture images and pre-generated ALTO are the ones published for the
searchable-manifest recipe, at `doc_fixtures/recipes/energy-index/`. The ALTO that
step 1 generates is not uploaded anywhere: the later steps use the published
copies as the adjunct origins. In your own process, upload the OCR output to an
HTTP(S) or S3 location the platform can fetch from.
