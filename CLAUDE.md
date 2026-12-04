
This is a platform documentation website.

Read the pages under the /usage path, starting at https://dlcs.github.io/public-docs/usage/concepts/ for an overview of what the platform does.

At the moment we are in the process of gradually moving the API documentation pages to this new site, from an older version at https://deploy-preview-2--dlcs-docs.netlify.app/api-doc/overview (the source code for these pages is the wip-skeleton branch at https://github.com/dlcs/docs/tree/wip-skeleton/pages/api-doc, which is locally at C:\git\dlcs\docs\pages\api-doc). The old version uses the Nextra framework (https://nextra.site/), the new version uses Starlight (https://starlight.astro.build/).

# The API this site documents

Until now (2026-06-24) I haven't shown you the source code of the API we are documenting here. But now I think it would be useful to do that, and to *begin examining the API code to verify/validate/cross reference what we are describing here*. It's https://github.com/dlcs/protagonist, specifically https://github.com/dlcs/protagonist/tree/develop/src/protagonist/API. This is available locally at C:\git\dlcs\protagonist. Other related repos are https://github.com/dlcs/iiif-presentation, which provides the API previously documented at https://deploy-preview-2--dlcs-docs.netlify.app/api-doc/iiif, which to consumers is part of the same product and is available locally at C:\git\dlcs\iiif-presentation, and https://github.com/dlcs/iiif-auth-v2 which provides the background implementation for https://deploy-preview-2--dlcs-docs.netlify.app/api-doc/access-control but as yet cannot be managed via the API - you have to put data into the database tables directly (we need to design the REST API for this). It is available locally at C:\git\dlcs\iiif-auth-v2. There may be other repos in https://github.com/dlcs, if you need any of them checked out locally I can do so.

Comparison with the actual, implemented API is important to find out if the documentation diverges - and if so, whether it or the code needs fixing.

# Python sample code

In the new site, each page of API documentation under C:\git\dlcs\public-docs\src\src\content\docs\api-doc\ will be accompanied by some sample code, stored in the C:\git\dlcs\public-docs\dlcs-docs-client directory and linked from the documentation markdown pages using a LinkCard component (for an example see C:\git\dlcs\public-docs\src\src\content\docs\api-doc\overview.mdx).

Analyse how the code here works and how it uses a very simple set of helper functions. The aim of this sample code is to be as clear as possible, focusing on the HTTP operations. It doesn't have async code, error handling or other features you would expect in a production-ready client library because its aim is to show the API as concisely as possible.

New - you can also use the API codebase implementation when building these tests.

# Older documentation is not accurate

Rather than just copy across all the mdx files from C:\git\dlcs\docs\pages\api-doc and adapting them to the new site framework, I am copying one section of a page at a time and rewriting some as I go, because the older documentation sometimes describes features that are not yet implemented. In moving the documentation to the new site, I want to ensure that everything in the documentation is accurate and works. Important concepts will be accompanied by a Python code sample as described. When I want to save some text that describes a feature that is not yet implmented, I copy it to a file in C:\git\dlcs\public-docs\scratch\api-doc - there is a .md file here for each mdx file in the C:\git\dlcs\public-docs\src\src\content\docs\api-doc folder. The contents of these "scratch" markdown files are really to act as notes for when the feature does become implemented.

# Help port the code

You will help me do this by helping me move documentation code over one section of a page at a time. I will ask you to write the Python code samples one by one as directed, and running them to see if they do as intended. This includes using the astro framework features like LinkCard instead of Nextra. Don't make any changes until asked and then proceed slowly as instructed.

Only do one ## markdown section at a time, always stop and wait for further instructions after each section as we port it.

# Current porting progress

24 api-doc pages have been ported. Most have accompanying Python code samples; the conceptual reference pages (collections, identifiers, size-restrictions) deliberately have none. The IIIF Presentation pages (orders 14-14.3, so the sub-group sits after Adjuncts) live in the subdirectory `api-doc/IIIF Presentation Resources/` — the directory name is the sidebar sub-group label, and each page pins its URL with a `slug:` frontmatter entry, so links to them are unchanged (`../iiif`, `../pipelines`, etc.).

| sidebar order | page file | code sample dir | notes |
|:---|:---|:---|:---|
| 1 | overview.mdx | p01_overview/ | |
| 2 | registering-assets.mdx | p02_registering/ | |
| 3 | collections.mdx | (none needed) | |
| 4 | entrypoint.mdx | p04_entrypoint/ | |
| 5 | customer.mdx | p05_customer/ | session 8: adjunctQueue, deleteImages (delete_images.py) |
| 5.5 | portal-users.mdx | p05_customer/ (portal_users.py) | added hygiene session 1; feature deprecation noticed |
| 6 | space.mdx | p06_space/ | |
| 7 | asset.mdx | p07_asset/ | |
| 7.5 | reprocessing.mdx | (none needed) | written from scratch 2026-08-14 (PO-directed, session 2); which field changes trigger reprocessing, per operation |
| 8 | queues.mdx | p08_queue/ | |
| 9 | batch.mdx | p09_batch/ | |
| 10 → 14.3 | pipelines.mdx | p10_pipelines/ | written session 7 from wire verification (manifest text pipeline); in the IIIF Presentation Resources group, so ordered 14.3; the PRO-09 adjunct-generation design seed stays parked in scratch/api-doc/pipelines.md |
| 11 | delivery-channels.mdx | p11_delivery_channels/ | |
| 12 | origin-strategy.mdx | p12_origin_strategies/ | |
| 13 | adjuncts.mdx | p13_adjuncts/ | |
| 15 | asset-queries.mdx | p15_asset_queries/ | |
| 16 | identifiers.mdx | (none needed) | written from scratch, not ported |
| 17 | named-queries.mdx | p16_named_queries/ | note: code dir is p16, not p17 |
| 18 | single-asset-manifest.mdx | p17_single_asset_manifest/ | note: code dir is p17, not p18 |
| 19 | size-restrictions.mdx | (none needed) | conceptual reference page (behaviour tables) |
| 20 | storage.mdx | p18_storage/ | |
| 21 | custom-headers.mdx | p19_custom_headers/ | session 8: Download filenames section (download_filename.py) |
| 14 | iiif.mdx | p22_iiif/ | session 7 port: shared concepts, URL forms, Show-Extras, reserved slugs, write semantics, errors, @context, the single operations table; session 8: revised for iiif-presentation 0.11/0.12 (hierarchical writes, agreement rule, hierarchical_writes.py) |
| 14.1 | iiif-collections.mdx | p23_iiif_collections/ | session 7 port: storage vs IIIF collections, ordering/paging, CRUD + cascade, search |
| 14.2 | iiif-manifests.mdx | p24_iiif_manifests/ | session 7 port: stored manifests, paintedResources/canvasPainting, creating from assets, update rules (#661 gotcha), reingest, pipelines pointer, manifests filter |
| 25 | access-control.mdx | (none possible) | honest stub, hygiene session 6: auth config not manageable via API (protagonist #538) |

## Pages not yet ported

- `roles.mdx` / `auth-service.mdx` — NOT to be created until protagonist #538 ships; links retargeted to `access-control.mdx#roles`

The roles / auth-service / access-control cluster covers IIIF Auth (iiif-auth-v2). That subsystem cannot currently be managed via the REST API — data must be inserted directly into database tables — so these pages cannot have working Python samples until that REST API is designed.

# Established conventions

## Starlight internal links

All internal links between pages in this Starlight site **must use `../` prefix** for sibling pages, e.g. `[Space](../space)` not `[Space](space)`. This is because Starlight serves pages with a trailing slash (e.g. `/api-doc/asset/`), so a bare relative link like `space` resolves to `/api-doc/asset/space` instead of `/api-doc/space`. Same-page anchor links (`[foo](#bar)`) do not need the prefix.

## Starlight components

Use these from `@astrojs/starlight/components`:
- `LinkCard` — to link to a Python code sample on GitHub. Always use the emoji 💻 in the title.
- `Aside` — replaces Nextra `Callout`. Types: `note`, `caution`, `danger`.
- `Card` — used on overview page only.

## Python code sample conventions

- Samples live in `dlcs-docs-client/p{N}_{page-name}/` numbered by sidebar order of the linked page.
- Each sample imports from `iiif_cs.py` (the helper module in `dlcs-docs-client/`) and `settings.py`.
- Key helpers: `get_cloud_services_resource(path)`, `post_resource(path, body)`, `put_resource(path, body)`, `patch_resource(path, body)`, `delete_resource(path)`, `pprint(obj)`, `wait_for_value(path, field, value, interval, retries)`, `BASIC_AUTH_HEADER`, `normalise_path(path)`.
- IIIF Presentation API samples (Manifests/Collections, `p22_iiif*/`) use the parallel helpers that target `settings.IIIF_CS_PRESENTATION_HOST`: `get_iiif_resource(path, extras=True)` (adds `X-IIIF-CS-Show-Extras: All`; `extras=False` = anonymous public client, redirects not followed), `put_iiif_resource(path, body, etag=None)` (send the ETag only when updating), `post_iiif_resource(path, body)` (both take `show_extras=False` to keep the credentials but omit the Show-Extras header, for writes to hierarchical URLs), `delete_iiif_resource(path, etag)`, `PRESENTATION_HEADERS`. Samples read `r.headers["ETag"]` explicitly so the If-Match rule stays visible.
- `settings.docs_space_id` is the space used for documentation examples.
- Public host (for IIIF-facing URLs, not the API) is derived as: `settings.IIIF_CS_API_HOST.replace("//api.", "//", 1)`.
- Code is intentionally simple: no async, no error handling, no retries — clarity over robustness.
- The LinkCard `href` points to the GitHub raw URL: `https://github.com/dlcs/public-docs/blob/main/dlcs-docs-client/{dir}/{file}.py`

## Recipes

Recipes are end-to-end workflow walkthroughs (as opposed to the per-resource api-doc pages). Added 2026-09-14; first recipe: `searchable-manifest`.

- Pages live in `src/src/content/docs/recipes/` — a collapsed autogenerated "Recipes" sidebar group, configured in `src/astro.config.mjs` after The API group.
- Code lives in `dlcs-docs-client/recipes/{recipe_name}/` (snake_case, a Python package): numbered step scripts run as modules from `dlcs-docs-client`, e.g. `python -m recipes.searchable_manifest.step_01_register_assets`; shared values in `recipe_settings.py`; the same `iiif_cs.py`/`settings.py` helpers and simplicity rules as the p{N} samples.
- Recipe fixtures (images, ALTO, etc.) are committed under `src/public/doc_fixtures/recipes/{name}/` and fetched by the scripts from the **published site** (`https://dlcs.github.io/public-docs/doc_fixtures/...`), so recipes run without the reader staging anything. Before a recipe's branch is merged, override with the `RECIPE_FIXTURE_BASE` env var pointing at the branch's raw.githubusercontent.com URL.
- Recipes state everything as verified wire behaviour, same as api-doc pages; known platform gaps get a removable caution `Aside` citing the tracking issue.
- Exception: a **provisional** recipe (first: `ocr-for-existing-manifest`, 2026-12-04, code in `recipes/ocr_existing_manifest/`) is a design draft that may show proposed, not-yet-working API. It must carry a `Provisional` sidebar badge and a caution `Aside` at the top naming the tracking issues, and every step must say whether it *works today* or is *proposed*.

## Resource conventions

- Most resources use `id` as their model identifier; the exception is `DeliveryChannelPolicy`, which uses `name` as the path element instead. (`NamedQuery` has a `name` property too, but is addressed by a minted GUID `id`.) This inconsistency is documented in `identifiers.mdx`.
- Domain/range tables follow this format in every property section:

```
| domain | range | readonly | writeonly |
|:---|:---|:---|:---|
| vocab:Type | xsd:type | True/False | True/False |
```

## Scratch files

`scratch/api-doc/{pagename}.md` holds text from the old docs that describes features not yet implemented, plus notes about open questions. These are not published — they're reference for when the feature lands.
