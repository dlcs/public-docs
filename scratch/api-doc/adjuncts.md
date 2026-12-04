# Adjuncts — scratch notes

## Creating an adjunct by supplying content separately (not yet implemented)

> ⟳ ADJ-01 ruled (a) 2026-08-26 (hygiene session 5): stays parked. Tracking ticket is protagonist **#1140** ("Adjuncts consisting of binary content"). Restore this section, the `content` field section below, and the PROV-15 fragments when #1140 ships; the validator's exactly-one-of `origin`/`externalId` rule must relax first.

This section was removed from adjuncts.mdx because the content endpoint cannot currently be POSTed to or read from.

The third mechanism creates the API resource for the adjunct, and then supplies the binary content in a separate step. Again, the adjunct can be created by PUT or POST:

```
POST https://api.dlcs.example/customers/2/spaces/5/images/b2921371x_0001.jp2/adjuncts
{
    "id": "mets-from-content.xml",
    "@type": "Dataset",
    "mediaType": "text/xml",
    "profile": "http://www.loc.gov/standards/alto/v3/alto.xsd",
    "label": { "en": [ "METS-ALTO XML" ] },
    "iiifLink": "seeAlso"
}
```

or by PUT (`id` is optional but if present, must match the PUT URL):

```
PUT https://api.dlcs.example/customers/2/spaces/5/images/b2921371x_0001.jp2/adjuncts/mets-from-content.xml
{
    "@type": "Dataset",
    "mediaType": "text/xml",
    "profile": "http://www.loc.gov/standards/alto/v3/alto.xsd",
    "label": { "en": [ "METS-ALTO XML" ] },
    "iiifLink": "seeAlso"
}
```

In both these cases the response is HTTP 201 Created, and the adjunct API resource is available immediately and looks like this:

```
GET https://api.dlcs.example/customers/2/spaces/5/images/b2921371x_0001.jp2/adjuncts/mets-from-content.xml
```
returns:

```json
{
    "@id": "https://api.dlcs.example/customers/2/spaces/5/images/b2921371x_0001.jp2/adjuncts/mets-from-content.xml",
    "@type": "Dataset",
    "mediaType": "text/xml",
    "profile": "http://www.loc.gov/standards/alto/v3/alto.xsd",
    "label": { "en": [ "METS-ALTO XML" ] },
    "iiifLink": "seeAlso",
    "motivation": null,
    "provides": null,
    "size": 0,
    "ingesting": false,
    "error": null,
    "created": "2025-09-22T16:49:29+00:00",
    "finished": "2025-09-22T16:49:29+00:00",
    "roles": [],
    "content": "https://api.dlcs.example/customers/2/spaces/5/images/b2921371x_0001.jp2/adjuncts/mets-from-content.xml/content"
}
```

The adjunct has no `publicId` property, and has a `size` of 0.

To change this we need to POST the content to the URL given by the adjunct's `content` property:

```
POST https://api.dlcs.example/customers/2/spaces/5/images/b2921371x_0001.jp2/adjuncts/mets-from-content.xml/content
<binary body>
```

This is a synchronous operation. Requesting the adjunct immediately will result in HTTP 200 OK, but the `ingesting` property is likely to be `true`. Once the POSTed content has been stored and measured and the adjunct record updated, the `ingesting` property will be `false`. Any error encountered will be recorded in the `error` property.

LinkCard: 💻 Create an adjunct by supplying content separately
→ scratch/api-doc/adjuncts-content_adjunct.py.txt (parked sample, moved out of the client 2026-08-26 — ADJ-15)

---

## content field (not yet implemented)

This section was removed from adjuncts.mdx because the content endpoint cannot currently be POSTed to or read from.

`/customers/{customer}/spaces/{space}/images/{assetId}/adjuncts/{adjunctId}/content`

A link to the adjunct content. Assuming the adjunct has been processed, an HTTP GET request will return the same bytes as the `publicId`, but without using any IIIF Auth via roles. If you have an API key to see the API adjunct, the same key will let you access the content at this URL.

The other use of `content` is to _supply_ the bytes of an adjunct, via HTTP POST. If created without an `origin` (or without a creating pipeline specified), the adjunct will have no content and size 0, _until_ the bytes of the adjunct are POSTed to this URL.

---

## No iiifLink / otherAdjuncts (not yet implemented)

> ⟳ ADJ-06 ruled (a) 2026-08-26 (hygiene session 5): stays parked. Tracking ticket is protagonist **#1142** ("Handle `otherAdjuncts` iiifLink" — API + Orchestrator + extra `@context`), which depends on **digirati-co-uk/iiif-net #62**. Restore this section, the fifth example adjunct in `iiif_link_adjuncts.py`, and the canvas output in single-asset-manifest.mdx when #1142 ships; the validator's `iiifLink` NotEmpty rule must relax first.

Removed from the iiifLink section and the single-asset-manifest examples. When implemented:

- `iiifLink` will accept a no or null value
- Adjuncts without `iiifLink` will appear in a non-standard `otherAdjuncts` property on the Canvas (defined in the single-asset-manifest @context)
- As `otherAdjuncts` is not a valid IIIF property, users should process and remove it when turning platform-generated IIIF into public-facing IIIF

The fifth adjunct in the iiifLink example (before removal):

```json
{
    "id": "link-unspecified-from-external.xml",
    "externalId": "https://dlcsstage-public-test-objects.s3.eu-west-1.amazonaws.com/images-with-text/b29820947_0014.jp2.xml",
    "@type": "Text",
    "mediaType": "text/xml",
    "label": { "en": [ "A link to a resource without a IIIF expression" ] }
}
```

The corresponding canvas output (before removal):

```jsonc
"otherAdjuncts": [     // new property (defined in single-asset-manifest @context)
    {
        "id": "https://dlcsstage-public-test-objects.s3.eu-west-1.amazonaws.com/images-with-text/b29820947_0014.jp2.xml",
        "type": "Text",
        "format": "text/xml",
        "label": { "en": ["A link to a resource without a IIIF expression"]}
    }
]
```

---

## label requirement — ✅ CLOSED 2026-08-26 (hygiene session 5, ADJ-07 ruled (a): stays optional)

> `label` remains optional/"recommended". The validator enforces nothing; IIIF Presentation 3 only says label SHOULD be present on seeAlso/rendering. Live prose now explains *why* it is recommended (manifest entries have no label without it). The original "required" wording below is kept as design history only.

The adjunct creation field-usage table originally marked `label` as **required** in all four columns (POST/PUT external, POST/PUT from origin), and the `### label` prose said it "is required when supplying the adjunct yourself". The validator (`API/Features/Adjuncts/Validation/HydraAdjunctValidator.cs`) does **not** enforce `label`, so the docs were softened to "recommended" to match current behaviour.

Open question: should the API require `label` when the user supplies the adjunct (the four scenarios above)? If so, add a `Label` NotEmpty rule to the validator and restore "required" in the table and prose. Original prose clause removed:
> It is recommended to always supply this, and is required when supplying the adjunct yourself.

---

## Old-doc prose preserved by the 2026-08-03 provenance re-audit

### `iiifLink` expression semantics (PROV-14) — **restore-candidate**

Explains what the field is *for*; dropped in the port, absent from the new `iiifLink`
section:

> "This property is used when the adjunct is _expressed_ by the platform in the IIIF
> Presentation API, either in the [single asset manifest](asset#manifest) or in a
> [Named Query](named-queries)."

### Content-POST fragments (PROV-15) — **park with the ADJ-01 `content` material**

Small fragments dropped without capture; they belong with the parked content-supply
workflow above (only meaningful if/when the `content` endpoint is built):

- rationale: "removing the need to manage the origin"
- on `publicId`: "or by POSTing binary content to the adjunct's ../content URI"
- field-usage table footnote: "** assumes you will provide content later by binary POST"
- field-usage table row: `content | ignored` (×4 columns)

## roles — ⏸ PARKED 2026-08-26 (hygiene session 5, ADJ-03 ruled (a))

> Removed from adjuncts.mdx because adjunct access control is not implemented: no `roles` column,
> Hydra property, validator rule or converter mapping exists; the Orchestrator serves hosted
> adjuncts openly (`OrchestrationAdjunct.RequiresAuth => false`, "Currently adjuncts are not
> auth-covered"; `AdjunctRequestHandler.cs` `// TBD - AUTH`). Tracking ticket: protagonist
> **#1141** "Adjuncts can be access-controlled". A live caution now states that adjuncts are served
> openly. Restore the passages below (and `"roles": []` in the example payloads + the field-usage
> table row) when #1141 ships — and re-decide the **parent-role inheritance rule** ("unless you
> explicitly provide `roles` as an empty array…") at that point; it is design intent, not shipped
> behaviour.

Paragraph after the externalId example:

> While `roles` can be specified when creating an adjunct via `externalId`, and will be stored on the adjunct, the platform will ignore them when serving the adjunct as it has no means of enforcing them.

Paragraph + Aside in "Registering multiple adjuncts":

> If an adjunct needs to be access-controlled, it specifies [roles](../asset#roles) in the same way assets do, and the platform will emit IIIF Auth services when referencing the adjunct in a manifest.
> 
> <Aside type="caution">
> For auth, adjuncts behave like assets on the File [delivery channel](../delivery-channels). Access control is enforced in _exactly_ the same way.
> </Aside>
>

Field section:

### roles

Works in the same way as [asset.roles](../asset#roles) and accepts the same values. If specified, it will result in the platform enforcing access control. IIIF Authorisation Flow 2.0 services will be emitted on the adjunct in any generated manifests.

Unless you explicitly provide `roles` as an empty array, adjuncts will be assigned the roles of their parent asset.

Clause removed from `### publicId`: "…e.g., `https://dlcs.example/adjuncts/2/5/b2921371x_0001.jp2/mets-from-origin.xml`, and access will be subject to any `roles` the adjunct has."

Field-usage table row:

| `roles`     | optional      | optional     | optional         | optional        | as IIIF auth                         |

## creator — ⏸ PARKED 2026-08-26 (hygiene session 5, ADJ-04 ruled (c): defer with pipelines)

> Not implemented (no Hydra property / column / validator / converter — dropped on input, never
> emitted). Deferred with the pipelines feature; tracked on the **dlcs/private-protagonist #13**
> "Adjunct-producing pipeline" epic (docs note posted there 2026-08-26) — no separate issue. The
> open design question (should the store-only half exist independently of pipelines?) is recorded
> in that comment. Restore the section, the `### profile` sentence, the field-usage row and the
> intro example's `creator` line when the epic delivers. (The intro example + narrative at
> adjuncts.mdx ~:63/:80 are rewritten under ADJ-16.)

Field section:

### creator

This is used to identify the process that created the adjunct — or if it has not been created yet, the process you want to invoke to create it. If you are supplying the adjunct yourself, for the platform to store and serve, you may supply a `creator` field which should be a fully qualified URI. The platform doesn't make use of this information, it just stores it with the adjunct for your reference. The URI is an identifier for _your_ external pipelines and processes.

If you are asking the platform to create the adjunct, you specify a value that matches one of the platform's known pipelines. On initial PUT or POST the platform enqueues the adjunct to be processed by that pipeline.

See [pipelines](../pipelines) for more detail. You can ignore this property if supplying the content of adjuncts yourself.

Sentence removed from `### mediaType`: "…you must supply a `mediaType`. If you are asking the platform to create the adjunct, by specifying a `creator` that matches one of the platform's known pipelines, you should _not_ supply `mediaType` because the platform will set this itself."

Sentence removed from `### profile`: "…sometimes not relevant or possible. If you are asking the platform to create the adjunct, by specifying a `creator` that matches one of the platform's known pipelines, you should _not_ supply `profile` because the platform will set this itself."

Field-usage table row:

| `creator`   | optional      | optional     | optional         | optional        | no                                   |

## source — ⏸ PARKED 2026-08-26 (hygiene session 5, ADJ-05 ruled (c): defer with pipelines)

> Not implemented (dropped on input, never emitted). Deferred with pipelines alongside `creator`;
> docs note posted on **dlcs/private-protagonist #13** 2026-08-26 (second comment) — no separate
> issue. Restore the section, the field-usage row and the intro example's `source` line when the
> epic delivers (intro example/narrative rewritten under ADJ-16).

Field section:

### source

Only valid when you are asking the platform to create the adjunct via a pipeline — and even then, only when you need to specify one of the other adjuncts. In most cases the platform can work out what source you mean. For many pipelines, the source is the asset itself (e.g., OCR) and for others there may only be one other adjunct that could be a suitable source (as in the `annotationsFromOCR` example above).

If you are supplying the adjunct yourself, for the platform to store and serve, you may supply a `source` that makes sense to you, if some external process has been involved. If the platform is creating the adjunct it will always set the source field to either the asset `@id` or one of the other adjunct `@id` values, and return the value on subsequent GETs. Whenever the platform serves an adjunct, and there is a source, it will always appear as a full URL.

Field-usage table row:

| `source`    | optional      | optional     | optional         | optional        | no                                   |

## deleteFrom on adjunct DELETEs — ⏸ NOT DOCUMENTED (2026-08-26, hygiene session 5, ADJ-11/ADJ-12)

> Both `DELETE …/adjuncts/{id}` and `POST /customers/{c}/deleteAdjuncts` accept `?deleteFrom=`
> (comma list, `ImageCacheTypeConverter`) and pass it into the delete notification — but the
> consumer ignores it: `CleanupHandler/Adjunct/AdjunctDeletedHandler.cs` only calls
> `DeleteFromOriginBucket`. **PO ruling: not implemented for adjuncts → not documented.**
> Tracking: protagonist **#1128** (extend varnish/cleanup handler for adjuncts). When that ships,
> add one sentence to `## HTTP operations` (single DELETE) and one to `## Deleting multiple
> adjuncts`, and cross-link whatever asset.mdx says about `deleteFrom` by then (currently nothing).

## size sentinels — ✅ REPLACED 2026-08-26 (hygiene session 5, ADJ-13 ruled (a))

> Original prose (old Nextra and live page until today): "This will be 0 if no content has been
> supplied yet, and it will be -1 if the origin has not been fetched or the asset has yet to be
> processed." Neither sentinel is produced: hosted create sets `Size = null`
> (`AdjunctUpsertService.cs:89`), nulls are omitted on the wire, and the Engine writes the real
> byte count on ingest (`FileChannelWorker.RecordAdjunctSizeChange`). Wire-proven on stage
> v1.13.2: POST 201 response has `ingesting: true` and **no `size` key**; GET after ingest has
> `size: 36032`. The "0 if no content supplied yet" case belongs to the parked content-POST
> workflow (ADJ-01 / #1140) — re-decide the pre-upload `size` value when that is designed.

## Intro example second member + pipeline narrative — ⏸ REPLACED 2026-08-26 (hygiene session 5, ADJ-16 ruled (a))

> The headline collection example's second adjunct was a *pipeline-generated* AnnotationPage
> (`creator: "pipeline:annotationsFromOCR/v0.9.1"`, `source` → the ALTO adjunct, no `origin`). It is
> now a caller-supplied AnnotationPage via `origin`; the narrative and Aside describe supplied
> adjuncts only and say pipelines are planned (no link — `../pipelines` is unported, PRO-09).
> The removed lines/paragraph (design intent, restore with the private-protagonist #13 epic):

```json
            "creator": "pipeline:annotationsFromOCR/v0.9.1",
            "source": "https://api.dlcs.example/customers/2/spaces/5/images/b2921371x_0001.jp2/adjuncts/b2921371x_0001.xml",
```

> "The second example does not have an `origin` but does have a `creator` with the value
> `"pipeline:annotationsFromOCR"`. This second adjunct was _made by the platform itself_ from the
> first adjunct (specified by the `source` field), using the _pipeline_ specified by the `creator`
> field." — Aside: "This page does not discuss pipelines that create adjuncts. From here on, all
> adjuncts mentioned are assumed to be created by the API caller. For adjuncts generated by the
> platform, see [pipelines](../pipelines)." — field-usage intro: "See [pipelines](../pipelines) for
> further clarification of how these fields are used when invoking a platform pipeline."

## IIIF-expression claims corrected to wire reality — DIS-19 verification pass, 2026-09-07

The generated-IIIF example and the `motivation`/`provides`/field-usage sections described the
*intended* expression; the DIS-19 verification pass (real adjuncts on a real asset, single-asset
manifest fetched from stage) showed four gaps, now tracked in **protagonist #1299**. PO context
(2026-09-07): `provides` and `size`/`fileSize` are *collected by design* now; emitting them is
deliberately deferred until the platform implements **IIIF Presentation 4** (planned, later). The
live page was corrected to actual output; restore the following when the P4 work / #1299 lands:

- `provides` on the inline annotation (was shown as `"provides": [ "transcript" ]`; docs said
  "will always appear in the resulting IIIF as an array of provides values").
- `fileSize` (IIIF P4) computed from `size` on seeAlso/annotations/rendering entries and inline
  bodies (example showed `"fileSize": 36032 // computed` etc.; field-usage table said
  "yes, as IIIF P4 property fileSize").
- `language` on the direct `annotations` AnnotationPage link (only `id`/`type`/`label` are emitted).
- `motivation` normalised to an array ("will always appear ... as an array of motivation values");
  actual output is the supplied string, scalar. Inline annotation `body` and `target` were also shown
  as arrays; actual output is a single object / string.

Verification evidence: `scratch/hygiene-sprint/dis-19-manifests/put-example-1-rusty-boat.json`.
Code: `Orchestrator/Infrastructure/IIIF/Manifests/ManifestV3Builder.cs` (`CreateExternalResource`,
`CreateInlineAnnotation`, `IIIFLinkType.Annotations` case).


## Session 8 (2026-12-04): adjunct access control SHIPPED (protagonist v1.15.0, #1310/#1312/#1322)

> The live caution below was replaced in adjuncts.mdx by an "Access control" note describing shipped
> behaviour, verified against the v1.15.3 tag: `DapperAdjunctRepository` joins the parent `Images.Roles`
> ("Adjuncts don't have their own roles, they inherit those of the parent Asset");
> `AdjunctRequestHandler` returns 401 when `RequiresAuth` and unauthenticated, and sets
> `Cache-Control: private, max-age=600`; `ManifestV3Builder.GetProbeServices` requests probe services
> only for `adj.IsHosted()` adjuncts with roles; probe route `auth/v2/probe/{c}/{s}/{image}/{adjunctId}`.
> The parked `roles` field section above stays parked: there is still no adjunct-level `roles`
> property, so the old "explicit empty array opts out of inheritance" rule did not ship.
> access-control.mdx Roles paragraph updated to match (original: "Roles apply to assets. [Adjuncts](../adjuncts) are not access-controlled, and a manifest generated by the platform is itself public: it is the image, audio and video services *inside* it that are protected.").
> WIRE VERIFICATION PENDING (stage 503 on 2026-12-04).

Original live text replaced:

<Aside type="caution">
Adjuncts are not currently access-controlled. Adjuncts hosted by the platform are served openly at their `publicId` regardless of any `roles` on the parent asset, and no IIIF Auth services are emitted for them in generated manifests. Do not register content that must stay restricted as a hosted adjunct of a restricted asset. A `roles` property sent when creating an adjunct is ignored and not stored.
</Aside>
