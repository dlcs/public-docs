import settings
from iiif_cs import (get_iiif_resource, post_iiif_resource, put_iiif_resource,
                     delete_iiif_resource, pprint)

customer = settings.IIIF_CS_CUSTOMER_ID
host = settings.IIIF_CS_PRESENTATION_HOST

# Writes to hierarchical URLs treat the platform as a plain IIIF repository:
# no slug or parent in the body, and no Show-Extras header (extras=False).
folder_path = f"/{customer}/docs-hierarchical-example"


def plain_manifest(id, label):
    """An ordinary IIIF Manifest, with none of the platform's extra properties."""
    return {
        "@context": "http://iiif.io/api/presentation/3/context.json",
        "id": id,
        "type": "Manifest",
        "label": {"en": [label]},
        "items": []
    }


def flat_url_of(hierarchical_path):
    """A GET of a hierarchical URL with credentials and Show-Extras redirects
    to the flat URL - this is how to find the identifier the platform minted."""
    r = get_iiif_resource(hierarchical_path)
    return r.headers["Location"]


# 1. PUT a Storage Collection at the path we want it to have. The last path
#    element becomes the slug; the parent is the root collection.
r = put_iiif_resource(folder_path, {
    "type": "Collection",
    "behavior": ["storage-collection", "public-iiif"],
    "label": {"en": ["Hierarchical writes example"]}
}, extras=False)
print(f"Created: {r.headers['Location']}")   # 201, the hierarchical URL
print()

# 2. POST a Manifest into that container. The URL is the parent, so the body
#    must still say what the slug is.
body = plain_manifest("https://example.org/not-used", "Posted into the container")
body["slug"] = "posted-manifest"
r = post_iiif_resource(folder_path, body, extras=False)
print(f"Created: {r.headers['Location']}")   # 201
pprint(r.json())                             # plain IIIF; id is the hierarchical URL
print()

# 3. PUT a Manifest copied from somewhere else, without editing it. Its id is
#    on a foreign host, so it is ignored: the URL decides where it lives.
r = put_iiif_resource(f"{folder_path}/copied-manifest",
                      plain_manifest("https://example.org/iiif/book1/manifest", "Copied from elsewhere"),
                      extras=False)
print(f"Created: {r.headers['Location']}")   # 201
print()

# 4. The platform minted a flat identifier for each of these resources
copied_flat_url = flat_url_of(f"{folder_path}/copied-manifest")
print(f"Flat URL of the copied manifest: {copied_flat_url}")
print()

# 5. If the body and the URL both say where the resource lives, they must agree
body = plain_manifest("https://example.org/not-used", "Disagreement")
body["slug"] = "a-different-slug"
r = put_iiif_resource(f"{folder_path}/one-slug", body, extras=False)
pprint(r.json())                             # 400
print()

# 6. Clean up. There is no hierarchical DELETE - delete at the flat URLs,
#    children first, each with its current ETag.
for path in [f"{folder_path}/posted-manifest", f"{folder_path}/copied-manifest", folder_path]:
    flat_url = flat_url_of(path)
    etag = get_iiif_resource(flat_url).headers["ETag"]
    delete_iiif_resource(flat_url, etag)     # 204
