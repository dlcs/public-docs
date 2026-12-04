> **2026-09-10 (Session 7): the live pipelines.mdx page now EXISTS** (order 10). It documents the
> RELEASED pipeline surface — the iiif-presentation manifest text/Index pipeline (request shape,
> staging/404, finishedPipelines lifecycle, Content Search augmentation) — and notes that
> adjunct-generation pipelines are planned. It deliberately documents NONE of the design seed below.
> Everything below this note is preserved untouched as the PRO-09 adjunct-generation design seed;
> the disambiguation the PRO-09 note asked for is handled on the live page ("currently one pipeline
> is available... more are planned").

> **2026-09-14 (recipes branch): wording correction on the live page.** The text-pipeline
> section originally said the pipeline indexes "their ALTO and plain-text Adjuncts";
> wire-verified twice during the searchable-manifest recipe spike that ONLY ALTO adjuncts
> are indexed (plain-text-only words never hit). The live page now says ALTO only. If
> plain-text indexing ships later, restore the broader claim (gap item on the recipes plan).

# COPIED WHOLESALE FROM OLD SITE

> **⟳ PRO-09 ruling (hygiene sprint session 3, 2026-08-17): KEEP DEFERRED.** This file
> remains the design seed for adjunct-generation pipelines; the page stays unpublished
> until the feature is built. Verified at ruling: protagonist implements none of it —
> not even the old text's `pipeline:test`; the adjunct subsystem stores/serves but
> generates nothing. Context for whoever picks this up:
> - **Name collision:** iiif-presentation has since shipped a *different* "pipelines"
>   concept — manifest-processing pipelines (`finishedPipelines` on Manifests,
>   iiif-presentation #620 closed 2026-07-09 via #633). A future `pipelines` docs page
>   must disambiguate manifest pipelines from the adjunct-generation pipelines below.
> - iiif-presentation reserves `pipelines` as a path slug (`SpecConstants.cs:16`).
> - Nearest live design work: protagonist RFC 024 (PDF via Text-Services, PR #1230)
>   and ADR 0012 (text-services-integration).
> - If the design is ever taken up, the SPA-01/#1249 pattern applies: mint an
>   RFC-writing ticket citing this seed rather than building from folklore.

# Pipelines

import { Callout } from 'nextra/components'

<Callout type="warning" emoji="⚠️">
  DO NOT USE THIS PAGE. This is simply to salvage some useful text from the adjuncts page now that that page doesn't cover pipelines.
</Callout>

## (Ragbag from old adjuncts page)

While the above is an example of a GET returning an already-created adjunct, the resource would be the same if supplied as a POST to this collection (assuming the METS-ALTO adjunct had already been added):

```
POST https://api.dlcs.io/customers/2/spaces/5/images/b2921371x_0001.jp2/adjuncts       
{
    "id": "b2921371x_0001.anno.json",
    "@type": "AnnotationPage",
    "label": { "en": [ "IIIF Annotations for b2921371x_0001.jp2" ] },
    "roles": [],
    "creator": "pipeline:annotationsFromOCR",
    "source": "b2921371x_0001.xml"
}
```

or a direct PUT:

```
PUT https://api.dlcs.io/customers/2/spaces/5/images/b2921371x_0001.jp2/adjuncts/b2921371x_0001.anno.json       
{
    "@type": "AnnotationPage",
    "label": { "en": [ "IIIF Annotations for b2921371x_0001.jp2" ] },
    "roles": [],
    "creator": "pipeline:annotationsFromOCR",
    "source": "b2921371x_0001.xml"
}
```

It's also possible to supply adjuncts _and_ specify pipeline operations on them in the same POST. For example, if that asset had no existing adjuncts the same result could be obtained with:

```
POST https://api.dlcs.io/customers/2/spaces/5/images/b2921371x_0001.jp2/adjuncts     
[
    {
        "id": "b2921371x_0001.xml",
        "@type": "Dataset",
        "label": { "en": [ "METS-ALTO text for b2921371x_0001.jp2" ] },
        "mediaType": "text/xml",
        "profile": "http://www.loc.gov/standards/alto/v3/alto.xsd",
        "origin": "https://s3-eu-west-1.amazonaws.com/example-bucket/digitised/b2921371x/v1/data/objects/alto/b2921371x_0001.xml",
        "roles": []
    },
    {
        "id": "b2921371x_0001.anno.json",
        "@type": "AnnotationPage",
        "label": { "en": [ "IIIF Annotations for b2921371x_0001.jp2" ] },
        "roles": [],
        "creator": "pipeline:annotationsFromOCR",
        "source": "b2921371x_0001.xml"
    }
]
```

The POST to the asset's [adjuncts](asset#adjuncts) collection can take a single adjunct, an array of adjuncts, or a Hydra Collection width an array of adjuncts as `member`.



## creator

This is used to identify the process that created the adjunct - or if it has not been created yet, the process you want to invoke to create it. If you are supplying the adjunct yourself, for the platform to store and serve, you may supply a `creator` field which should be a fully qualified URI. The platform doesn't make use of this information, it just stores it with the adjunct for your reference. The URI is an identifier for _your_ external pipelines and processes. 

If you are asking the platform to create the adjunct, you specify a value that matches one of the platform's known pipelines. On initial PUT or POST the platform enqueues the adjunct to be processed by that pipeline.

See [pipelines](pipelines) for more detail. You can ignore this property if supplying the content of adjuncts yourself.

Current defined pipelines are:

(only one of these is supported so far!)

| name | description |
|:-----|:------------|
| pipeline:test               | Generates a text file adjunct that contains the size of the asset file in bytes |
| pipeline:OCR                | Generates METS-ALTO XML from the asset (assuming the asset is an image) |
| pipeline:annotationsFromOCR | Generates IIIF (W3C) web annotations from a supported OCR format such as METS-ALTO or hOCR |
| more...                     |           |
| pipeline:AVTranscript       | ... |
| pipeline:HTR                | ... |
| pipeline:sentiment          | ... |
| pipeline:NER                | ... |
| pipeline:imageDescription   | ... |
| pipeline:paletteInfo        | ... |

### pipeline versions

The above examples are _unversioned_ - the intention is "use the latest version of this pipeline". Once the pipeline has processed, the `creator` value given to the new adjunct will include a version part:

```
{
    "creator": "pipeline:OCR/v0.9.1"
}
```

You can specify the full versioned pipeline in the initial call (e.g., to ensure consistency over time).

## source

Only valid when you are asking the platform to create the adjunct - and even then, only when you need to specify one of the other adjuncts. In most cases the platform can work out what source you mean. For many pipelines, the source is the asset itself (e.g., OCR) and for others there may only be one other adjunct that could be a suitable source (as in the `annotationsFromOCR` example above). 

If you are supplying the adjunct yourself, for the platform to store and serve, you may supply a `source` that makes sense to you, if some external process has been involved. If the platform is creating the adjunct it will always set the source field to either the asset `@id` or one of the other adjunct `@id` values, and return the value on subsequent GETs. Whenever the platform serves an adjunct, and there is a source, it will always appear as a full URL. When referring to one of the other adjuncts in a POST or PUT, you may supply either the full URL or the last path part, the implied `id` (as in the examples above). If specified at all, an adjunct's `source` can only be one of the other adjuncts, making this reference unambiguous.


# Adjunct creation field usage 

THIS TABLE IS OUT OF DATE, the one in adjuncts has been updated

See [pipeline](pipelines) for further clarification of how these fields are used when invoking a platform pipeline.

The following table assumes that you are responsible for the binary content of the adjunct.


| Field       | POST existing | PUT existing         | POST create | PUT create           | appears in IIIF  |
|:------------|---------------|----------------------|-------------|----------------------|------------------|
| `@id`       | not allowed   | optional, must match | not allowed | optional, must match | no               |
| `id`        | not allowed   | optional, must match | not allowed | optional, must match | as last path element if not external |
| `origin`    | optional      | optional             | not allowed | not allowed          | no               |
| `externalId`| optional      | optional             | not allowed | not allowed          | no               |
| `@type`     | required      | required             | not allowed | not allowed          | yes              |
| `mediaType` | required      | required             | not allowed | not allowed          | yes, as `format` |
| `profile`   | optional      | optional             | not allowed | not allowed          | yes              |
| `label`     | required      | required             | optional    | optional             | yes              |
| `language`  | optional      | optional             | optional    | optional             | yes              |
| `roles`     | optional      | optional             | optional    | optional             | as IIIF auth     |
| `creator`   | optional      | optional             | required    | required             | no               |
| `source`    | not allowed   | not allowed          | depends     | depends on pipeline  | no               |
| `publicId`  | not allowed   | not allowed          | not allowed | not allowed          | The IIIF `id`    |
| `size`      | not allowed   | not allowed          | not allowed | not allowed          | yes              |
| `content`   | not allowed   | not allowed          | not allowed | not allowed          | no               |


# More examples

The examples so far show a pipeline using an existing adjunct as source. However, that same pipeline could use an adjunct that itself had been created by a pipeline. In the following example, the platform is doing the OCR itself, and then using the OCR output to generate IIIF annotations.

Assume an image asset with _no_ adjuncts:

```
POST https://api.dlcs.io/customers/2/spaces/5/images/b2921371x_0001.jp2/adjuncts     
[
    {
        "id": "b2921371x_0001.xml",
        "label": { "en": [ "METS-ALTO text for b2921371x_0001.jp2" ] },
        "creator": "pipeline:OCR"
    },
    {
        "id": "b2921371x_0001.anno.json",
        "label": { "en": [ "IIIF Annotations for b2921371x_0001.jp2" ] },
        "creator": "pipeline:annotationsFromOCR"
    }
]
```

This is enough information for the platform to process the pipelines in the correct order, assign `source` values, etc.

Once this process has finished, the result would be:

`GET https://api.dlcs.io/customers/2/spaces/5/images/b2921371x_0001.jp2/adjuncts`

```json copy
{
    "@context": "https://dlcs.github.io/vocab/context/future.json",
    "@id": "https://api.dlcs.io/customers/2/spaces/5/images/b2921371x_0001.jp2/adjuncts",
    "@type": "Collection",
    "totalItems": 2,
    "member": [
        {
            "@id": "https://api.dlcs.io/customers/2/spaces/5/images/b2921371x_0001.jp2/adjuncts/b2921371x_0001.xml",
            "@type": "Dataset",
            "label": { "en": [ "METS-ALTO text for b2921371x_0001.jp2" ] },
            "mediaType": "text/xml",
            "profile": "http://www.loc.gov/standards/alto/v3/alto.xsd",
            "language": [ "en" ],
            "roles": [],
            "creator": "pipeline:OCR/v0.9.1",
            "source": "https://api.dlcs.io/customers/2/spaces/5/images/b2921371x_0001.jp2",
            "publicId": "https://dlcs.io/adjuncts/2/5/b2921371x_0001.jp2/b2921371x_0001.xml",
            "size": 240563,
            "content": "https://api.dlcs.io/customers/2/spaces/5/images/b2921371x_0001.jp2/adjuncts/b2921371x_0001.xml/content"
        },
        {
            "@id": "https://api.dlcs.io/customers/2/spaces/5/images/b2921371x_0001.jp2/adjuncts/b2921371x_0001.anno.json",
            "@type": "AnnotationPage",
            "label": { "en": [ "IIIF Annotations for b2921371x_0001.jp2" ] },
            "mediaType": "application/json",
            "language": [ "en" ],
            "roles": [],
            "creator": "pipeline:annotationsFromOCR/v0.9.1",
            "source": "https://api.dlcs.io/customers/2/spaces/5/images/b2921371x_0001.jp2/adjuncts/b2921371x_0001.xml",
            "publicId": "https://dlcs.io/adjuncts/2/5/b2921371x_0001.jp2/b2921371x_0001.anno.json",
            "size": 390553,
            "content": "https://api.dlcs.io/customers/2/spaces/5/images/b2921371x_0001.jp2/adjuncts/b2921371x_0001.anno.json/content"
        }
    ]
}
```


---

## Session 8 (2026-12-04) — PARKED: text, PDF and transcription links (#678)

**PROMOTED later the same day (PR #30).** After stage's text services came back, public manifests from the
text pipeline DID carry both `rendering` links (PDF 200 `%PDF-1.7`, text 200) and line/word `annotations` on
canvases with text (`/15/ocr-recipe`, and `/15/energy-index` once re-saved; stage still 0.11.0 / 1.14.0).
The section is now on pipelines.mdx with wire-confirmed shapes, and the recipe caution is gone. Two claims
below were NOT promoted because they are source-only: the PDF appearing only for image canvases, and authored
`rendering`/`service`/`annotations` entries being kept.

Text formats, wire-checked the same day: ALTO and hOCR are indexed (hOCR recognised by a mediaType containing
`hocr`, or the word in the label); plain text ends `CompletedNoOperation` "No text resources found".
W3C TextualBody annotations as an indexed format: in text-services source, not wire-checked. Original
usage/enrichment.mdx sentence, replaced in PR #30: "Formats include plain text, METS-ALTO, hOCR and W3C
TextualBody annotations." The next sentence was also replaced (the platform now does generate the services):
"Currently these services would sit outside the platform, but in a future version, the platform will generate
search services from text-bearing adjuncts."

Original recipe caution, removed in PR #30: "The PDF (and the raw extracted text, and word/line-level
annotation pages) is **generated but may not yet be linked from the public Manifest**. Linking was added under
iiif-presentation #678, but the links were not present on Manifests we tested in December 2026."

Source-verified in iiif-presentation v0.11.0+ (`TextManifestAugmentor.AddRendering` / `AddCanvasAnnotations`)
and text-services v2.0.0 (`TextAugmentedRequest.cs`), but **not present on the wire on stage** on 2026-12-04
(stage = iiif-presentation 0.11.0; public manifests from the text pipeline had a SearchService2 but
`rendering: null` and no canvas `annotations` — the deployed text-services evidently predates the links).
Promote to pipelines.mdx (before the closing "Deleting the Manifest" sentence) and replace the recipe's
caution once a public manifest on stage shows the links; then confirm the example ids from the wire.

### Text, PDF and transcription links

The same pipeline run produces more than a search index, and the public Manifest links to each product:

- a Manifest-level `rendering` for the **plain text** of the whole work (`"format": "text/plain"`, label "View as plain text");
- a Manifest-level `rendering` for a **PDF with an embedded text layer** (`"format": "application/pdf"`, label "Download as PDF") — only when the Manifest has image canvases;
- on each canvas that has text, two `annotations` references: a **line-level** and a **word-level** transcription `AnnotationPage`.

```json
"rendering": [
    {
        "id": "https://dlcs.example/rendering/pdf/v1/99/iiif/ms-125",
        "type": "Text",
        "label": {"en": ["Download as PDF"]},
        "format": "application/pdf"
    },
    {
        "id": "https://dlcs.example/text/v1/99/iiif/ms-125",
        "type": "Text",
        "label": {"en": ["View as plain text"]},
        "format": "text/plain"
    }
]
```

A `rendering`, `service` or `annotations` entry you authored yourself is kept; the platform only adds entries whose `id` is not already present.

