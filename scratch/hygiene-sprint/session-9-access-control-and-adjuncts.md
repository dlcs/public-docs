# Hygiene Sprint · Session 9 · Access control, and the adjuncts page (Block 5)

> **PREPARED 2026-12-04, NOT YET RUN.** No date set. Needs the room: PO (Tom) + Donald + Jack.
> This is the part of the session-8 scope ("Block 5") that could not be done solo, plus the adjunct
> findings from the session-8 audit. Sessions 0-7 used register cards; this file uses the same card shape
> so the items can be added to `register.md` when the session runs.

## Why this needs the room

Session 8 could correct docs wherever the released code was unambiguous. Everything here needs a
decision first: either the behaviour may not be the intended one, or the feature is not released and
its public shape is still being designed.

## Pre-flight (do at the start of the sitting — these facts go stale)

State on 2026-12-04, to be re-checked:

| What | State on 2026-12-04 |
|:--|:--|
| Latest tags | protagonist v1.15.3 · iiif-presentation v0.12.0 · iiif-auth-v2 v1.3.0 · text-services v2.0.0 |
| Stage `/version` | protagonist 1.14.0 · iiif-presentation 0.11.0 (stage lags the tags) |
| iiif-auth-v2 unreleased on `main` | role combinations (AND/OR role entries, PR #83), appointment API fixes, a `Management` project with tests |
| protagonist RFC 027 | "Access Control Model: Role Combinations, IP-Restrictions and Appointments" — on develop (PR #1330 merged) |
| protagonist #538 | open — "Manage Auth Services via API" |

Checks: `/version` on `api.` and `iiif.` stage hosts; new releases of all four repos; whether the
iiif-auth-v2 Management API has been released and deployed; state of the issues listed in Part C.
If stage is 503 on every host it is switched off — ask for it to be started.

---

## Part A — Access control (the original Block 5)

Live state: `access-control.mdx` is an honest stub (auth config cannot be managed through the API).
`roles.mdx` and `auth-service.mdx` are deliberately not created, pending #538. Session 6 captured cards
AUTH-04..11 as considerations on #538, and the room said a design process was needed.

### S9-A1 · What is the public management surface for access control?
- **Current state:** #538 open. iiif-auth-v2 has an unreleased Management project. Nothing is documented.
- **Decision needed:** Is the Management API the answer to #538, and is it customer-facing or operator-only?
  Under what host and path will customers reach it, and with what credentials?
- **Possible outputs:** a design note / RFC; a go or no-go on porting `roles.mdx` and `auth-service.mdx`.
- **Docs consequence:** if it is customer-facing and released, port the two pages with Python samples;
  otherwise the stub stays and says who to ask.

### S9-A2 · RFC 027: what do we document, and when?
- **Current state:** RFC 027 changes the model (role kinds, role providers of type IpRestriction and
  Appointment, role combinations, per-reason probe wording). Partly implemented, unreleased.
- **Decision needed:** Which parts will ship first, and in which release? Does the asset `roles` property
  change shape for API callers (flat list today, "any one role grants access")?
- **Docs consequence:** `asset.mdx#roles`, `access-control.mdx#roles`, `reprocessing.mdx` (roles some↔none),
  `custom-headers.mdx#role`, and the adjunct access-control note all describe today's flat model.
  Agree the watch-list of release-gated twins now, as was done for 0.11.

### S9-A3 · Wire-verify the access control that has shipped
- **Current state:** documented from source only, because stage is on 1.14.0 / 0.11.0: adjunct access
  control and the adjunct probe service (protagonist 1.15.0), access-controlled assets and adjuncts in
  stored manifests (iiif-presentation 0.12.0).
- **Needed:** stage on 1.15.x / 0.12, and an asset with roles on customer 15 (needs auth config in the
  database — who sets it up?).
- **Output:** a Python sample for a role-protected asset with a hosted adjunct (401 without a session,
  probe service in the single-asset manifest and in a stored manifest), if the room agrees a sample is
  possible without a management API.

### S9-A4 · Session 6 considerations still parked on #538
- Re-read AUTH-04..11 on the issue with the room; close the ones RFC 027 answers, keep the rest.

---

## Part B — The adjuncts page

Source: session-8 audit of `adjuncts.mdx` against protagonist v1.15.3, with a probe on stage (1.14.0).
None of these has a protagonist issue. Evidence is in `session-8-log.md` ("Adjuncts page audit").
Nothing on the page has been changed for these.

### Questions for the room (behaviour may not be the intended one)

#### S9-B1 · A multi-adjunct POST never returns 200 — revisits XC-12
- **Docs say:** 201 when every member is new, 200 when any member updated an existing adjunct (the XC-12
  ruling, session 0).
- **Code does:** POST is create-only (`CreateOrUpdateAdjunct(..., createOnly: isPost)`). If any `id`
  exists the whole request fails with 409 and nothing is created. Wire: POST of one existing + one new
  → 409, and the new one did not exist afterwards.
- **Decision needed:** Is create-only POST intended? If yes, withdraw the XC-12 wording for this endpoint
  and remove `200` from the POST row. If POST was meant to upsert, it is a code issue.
- **Also check:** does the XC-12 wording hold anywhere? The adjunct queue POST always returns 201.

#### S9-B2 · A supplied `@id` is ignored
- **Docs say:** it "must not conflict with any of the other fields"; field table says "must match".
- **Code does:** no check. Wire: POST and PUT with an `@id` naming a different asset both succeeded.
- **Decision needed:** reject a conflicting `@id` (as the docs claim, and as iiif-presentation now does for
  body `id`), or document it as ignored?

### Plain corrections (no decision needed, do in the room for sign-off)

| # | Correction | Evidence |
|:--|:--|:--|
| S9-B3 | Add `404 Not Found` to the POST and PUT rows (asset does not exist). | wire |
| S9-B4 | Field table: `id` on "POST from origin" is **required**, not "not allowed"; `@id` there follows B2. | validator + wire (400 without `id`) |
| S9-B5 | Remove the `batch` link (and the trailing comma) from the direct-create "from origin" example; only the adjunct queue sets a batch. Say "direct POST or PUT", not just PUT. | wire |
| S9-B6 | `externalId` is not "only valid when creating": a PUT can switch a hosted adjunct to external (200, `publicId` changes). | wire |
| S9-B7 | Examples: unset properties are omitted, not `null` (`motivation`, `provides`, `batch`, `size` while ingesting); `error` was `""` after ingest; the context is `…/contexts/Adjunct.jsonld`, not `future.json`. Regenerate the examples from the wire. | wire |

### Speculative text to park in `scratch/api-doc/adjuncts.md`

| # | Text | Why |
|:--|:--|:--|
| S9-B8 | `label`: "For platform-generated adjuncts, a default label will be assigned…" | no platform-generated adjuncts |
| S9-B9 | `origin`: "An origin is not allowed when asking the platform to create the adjunct via a pipeline…" | same |
| S9-B10 | `batch`: "Batches may also be archived … (greater than one year)" | no archiving code found — ask the room; the same sentence may be on `asset.mdx` |
| S9-B11 | Field table preamble: "assumes that you are responsible for the binary content" | implies a pipeline alternative |

### S9-B12 · Remove the "still under development" caution?
- **Decision needed (PO):** once B1-B11 are done, can the caution at the top of `adjuncts.mdx` go?
  The `asset-queries.mdx` caution was re-checked in session 8 and is still accurate; it stays.

### Not re-verified in the audit
The `iiifLink` IIIF output example and the `deleteAdjuncts` section (both wire-verified in sessions 5 and
DIS-19). Re-run `p13_adjuncts/*` at the start of Part B.

---

## Part C — Carried items (status check, not cards)

1. **Stage upgrade to 1.15.x / 0.12** — then run `p19_custom_headers.download_filename`, wire-check
   upscaling, and do S9-A3.
2. **Text / PDF / transcription links** — parked in `scratch/api-doc/pipelines.md`; promote when a stage
   manifest shows `rendering` and canvas `annotations`. Which text-services version is deployed?
3. **Named-query PDF 500** on stage (Donald checking the startup script) — re-run
   `p16_named_queries.named_query_outputs`; docs say 202 while unavailable.
4. **iiif-presentation #677** — repro comment posted 2026-12-04; Jack to re-run step 5.
5. **`deleteFrom`** — still undocumented for assets and adjuncts (#1128). Any change?
6. **October announcement** says the legacy host sends a `Deprecated` header; the wire header is
   `Deprecation`. Fix the announcement?
7. **Open design issues from earlier sessions**, for a yes/no on movement: protagonist #566, #970, #1140,
   #1142, #1248, #1249, #1250, #1252, #1253, #1264, #1270, #1279, #1299, #1340; iiif-presentation #648,
   #656, #659, #661.
8. **Develop-only surface to keep off the published site** until released: adjunct without content
   (#1338), role combinations, IP / appointment roles, manifest tags and behavior columns, modified-date
   ordering, SVG, PDF cover page, improved finished-pipeline status (#725).

## Suggested running order

1. Pre-flight (10 min).
2. Part B questions B1-B2, then sign off B3-B12 — small, concrete, and unblocks a docs PR the same day.
3. Part A — A1 and A2 are the long discussion; A3 only if stage has been upgraded.
4. Part C as a status round.

## Expected outputs

- A docs PR for `adjuncts.mdx` (Part B), with replaced text preserved in `scratch/api-doc/adjuncts.md`.
- Issues raised for anything B1 or B2 turns into a code change.
- A decision record for A1/A2 and a watch-list of release-gated twins for RFC 027.
- Register cards S9-* added to `register.md` with rulings.
