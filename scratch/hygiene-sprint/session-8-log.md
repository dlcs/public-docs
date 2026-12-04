# Session 8 (2026-12-04) — solo hygiene pass (no Jack / Donald)

Scope agreed with Tom: Blocks 1-4. Block 5 (access-control / iiif-auth-v2 management API, RFC 027, open
design issues) needs the team and is not started.

Released versions verified against (git tags, read-only worktrees): protagonist **v1.15.3**,
iiif-presentation **v0.12.0**, iiif-auth-v2 v1.3.0, text-services v2.0.0.

## Block 1 — release-gated twins promoted (protagonist v1.14.0+)
entrypoint `queue` link · customer `adjunctQueue`, `deleteImages` · space/asset `id` conflict → 400 ·
asset `manifest` property (registering-assets, single-asset-manifest sample) · storage `storagePolicy`
customer-level only · batch adjunct links/errors, 404 rows · queues wording (active / batchesWaiting,
adjunct queue no longer "under development") · named-query PDF purge 204, raw-resource order ·
reprocessing: roles some↔none reprocesses.

## Block 2 — IIIF Presentation 0.11 / 0.12 revision
See `scratch/api-doc/iiif.md`, "Session 8" (replaced text preserved there, with code citations).
Hierarchical POST/PUT · four-way write table · agreement rule + body `id` table · slug characters ·
201 + Location on all creates · publicId settable · choiceOrder rules · text/PDF/transcription links
(written, then PARKED in scratch/api-doc/pipelines.md after a negative wire result; recipe caution reworded, not removed) · access-controlled assets in stored manifests.

## Block 3 — statements that had become false
Adjunct access control (now inherited from the asset) · upscaling (`max` never upscaled, AllowUpscaling) ·
access-control stub (customer links gone) · recipe step 5 public-host derivation.

## Block 4 — newly documented
`?filename={id}` download (RFC 026) on custom-headers.mdx · expanded `items` in API views (#670) ·
adjunct probe service (adjuncts.mdx access-control note).

## New / changed samples
New: `p05_customer/delete_images.py`, `p19_custom_headers/download_filename.py`,
`p22_iiif/hierarchical_writes.py`. Helpers: `put_iiif_resource` / `post_iiif_resource` gain `show_extras=False`.
Changed: p04 entrypoint, p05 get_and_add_spaces, p06 space, p09 batch (both), p16 named_query_outputs,
p17 single_asset_manifest, recipe step 5 (a step 4 change was made and reverted with the parked links).

## Findings to raise with the team
1. **Bulk PATCH of `roles` now reingests synchronously** for members moving between roles and no roles
   (`AssetPreparer` roles check + bulk PATCH routed through `CreateOrUpdateImage`). Could be slow on 500.
2. **Round-tripped `publicId` blocks renames**: GET API view, change `slug`, PUT → 400 unless `publicId`
   is also changed/removed. Documented; is it intended?
3. `deleteFrom` on `deleteImages` remains undocumented (as for adjuncts).
4. adjuncts.mdx still opens with a "still under development" caution, and asset-queries.mdx has one too —
   PO call whether they can go.
5. #648 (Show-Extras not required on flat writes) still open; flat writes still 403 without it.

## Wire verification
See the end of this file (appended when stage was available).

### Wire results (stage, 2026-12-04, after it was switched back on)

Stage versions: protagonist **1.14.0**, iiif-presentation **0.11.0** (`/version`). So stage lags the
latest tags (1.15.3 / 0.12.0); anything first shipped after those versions is source-verified only.

**Wire-verified (green):**
- Block 1: `p04_entrypoint.entrypoint` (queue link), `p05_customer.delete_images` (201/200/204/404),
  `p05_customer.get_and_add_spaces` (POST space with id → 400), `p09_batch.*` (new links resolve),
  `p16_named_queries.named_query_outputs` (purge 204), `p17_single_asset_manifest` (asset `manifest`).
- Block 2 (0.11): `p22_iiif.hierarchical_writes`, `p22_iiif.url_forms`, `p23 collection_lifecycle`,
  `p24 manifest_lifecycle`, `p24 manifest_from_assets`, `p10 manifest_pipeline`, plus a rule-by-rule probe:
  collection PUT-create 201 + Location · flat write without Show-Extras 403 · stale `publicId` on rename
  400 SlugMustMatchPublicId (200 once removed) · body `id` = own flat URL used on POST, repeat 409
  IdAlreadyExists (flat and hierarchical POST) · `publicId`-only flat PUT 201 · body id ≠ URL 400
  IdMustMatchUrl · bad slug character 400 · hierarchical POST no slug 400 MissingSlug · slug from
  hierarchical body id 201 · missing parent 400 · other-customer body id 400 · anonymous 401 · IIIF
  Collection as parent 409 · hierarchical PUT existing: 412 without If-Match, 200 with · create with
  If-Match 412 ETagNotAllowed · hierarchical DELETE 405 · expanded `items` in API view and search, absent
  from public view.
- Legacy host is live on stage: anonymous `presentation-api.*` → 301 (GET) / 308 (POST) to `iiif.*`;
  authorised requests served in place with `Deprecation` + `Link rel="successor-version"`. Samples that
  make anonymous requests (`extras=False`) need `IIIF_CS_PRESENTATION_HOST` = the `iiif.*` host.

**Not wire-verifiable on stage yet (source-verified against the release tags only):**
- protagonist 1.15.x: adjunct access control + adjunct probe service, `?filename={id}`
  (`p19_custom_headers.download_filename` runs but no Content-Disposition on 1.14.0), upscaling rules.
- iiif-presentation 0.12.0: access-controlled assets in stored manifests.
- choiceOrder validation messages (0.11, not probed — needs assets).

**Parked after a negative wire result:** text/PDF/transcription links (see scratch/api-doc/pipelines.md).

**Other observations:**
- **#677 still reproduces** on 0.11.0: recipe step 5 → pipeline `CompletedNoOperation`, no search service,
  assets not reingested, canvas ids preserved, OCR seeAlso present.
- Named-query `pdf` projection returned **500** twice (control file `inProcess: true`) shortly after stage
  start — docs say 202 where PDF generation is unavailable. Re-check once stage has settled.

### Team answers (Donald, 2026-12-04)
- #677: Jack could not reproduce (it reproduced again here on 0.11.0 — see above).
- Stale `publicId` blocking a rename: **intended** — `publicId` and `slug` must match, the latter is part of the former.
- Bulk PATCH of roles reingesting: **fine/intended** — adding or removing roles can change which thumbs are generated.
- Named-query PDF 500: to be checked; the PDF service (fireball) may be missing from the stage startup script.
- Presentation host: `iiif.*` is right; `presentation-api.*` is kept for backwards compatibility.
- PO (Tom): keep the 1.15.x / 0.12 source-verified content in the PR.

### Follow-up (2026-12-04, later)
- Legacy hostname behaviour documented on iiif.mdx (`### The legacy hostname`) from the stage wire results
  above. NB the header is `Deprecation` (RFC 9745); the October announcement says `Deprecated`.
- IIIF samples re-run with `.env` pointing at `iiif.*`: url_forms, manifest_lifecycle, hierarchical_writes,
  collection_lifecycle all green.
- asset-queries.mdx caution re-checked against v1.15.3 `AssetFilter`: still accurate (no tags / roles / id
  filters), left in place. `deleteFrom` stays undocumented per the session-5 PO ruling.
- #677 repro comment posted on the issue.

## Adjuncts page audit (2026-12-04) — Block 5 input, nothing changed on the page

Audit of `adjuncts.mdx` against protagonist v1.15.3 (`API/Features/Adjuncts/*`, `API/Converters/AdjunctConverter.cs`,
`DLCS.HydraModel/Adjunct.cs`) plus a probe on stage (1.14.0, customer 15, throwaway asset `s8-adj-probe`, cleaned up).
PO decision: fix these in the room with Jack and Donald, not solo. Cards: `session-9-access-control-and-adjuncts.md`.

Wire results:
- POST two new external adjuncts → 201; a `roles` property in the body is not stored or returned.
- POST one existing + one new → **409** "Create failed. Adjunct or adjuncts with id(s) in (e1,e3) already exists";
  the new one was not created. So a POST never returns 200 (contradicts the XC-12 wording on the page).
- POST and PUT with an `@id` naming a different asset → 201 / 200 (ignored).
- POST and PUT to a missing asset → **404** "Asset with id '…' not found" (not in the tables).
- Direct POST and PUT with `origin` → 201, `ingesting: true`, no `size`, no `batch`, no `finished`; later
  `size` 129, `ingesting: false`, `error: ""`, still no `batch`.
- PUT of that hosted adjunct with `externalId` → 200, `publicId` becomes the external URL.
- POST without `id` → 400 "Adjunct identifier could not be found"; without origin/externalId → 400; without
  `mediaType` → 400.
- Response shape: member `@context` is `https://api…/contexts/Adjunct.jsonld`; unset properties are omitted.

Inaccuracies (7): multi-POST 200; missing 404s; `@id` "must match"; field table `id` "not allowed" on POST
from origin; `batch` link in the direct-create example; `externalId` "only valid when creating"; `null`
properties and `future.json` context in examples.
Speculative (4): default label for platform-generated adjuncts; origin not allowed via a pipeline; batches
archived after a year; field-table preamble. No protagonist issue covers any of these; XC-12, ADJ-12,
ADJ-17 and ADJ-18 in the register are the nearest records.
