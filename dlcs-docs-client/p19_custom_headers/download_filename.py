import requests
import settings
from settings import docs_space_id, docs_space_name
from iiif_cs import put_resource
from p06_space.ensure_space import ensure_space

asset_id = "download-filename-example"
public_host = settings.IIIF_CS_API_HOST.replace("//api.", "//", 1)


def register_asset(space_id=docs_space_id):
    """PUT an image asset so there is something to download."""
    ensure_space(space_id, docs_space_name)
    asset = {
        "mediaType": "image/jpeg",
        "origin": "https://dlcs.github.io/public-docs/doc_fixtures/rusty-boat.jpg"
    }
    path = f"/customers/{settings.IIIF_CS_CUSTOMER_ID}/spaces/{space_id}/images/{asset_id}"
    r = put_resource(path, asset)
    print(f"PUT {asset_id} returned status: {r.status_code}")
    print()


def get_image(query="", space_id=docs_space_id):
    """Request an image the way a browser would, and show the Content-Disposition header."""
    url = f"{public_host}/iiif-img/{settings.IIIF_CS_CUSTOMER_ID}/{space_id}/{asset_id}/full/max/0/default.jpg{query}"
    r = requests.get(url)
    print(f"GET {url}")
    print(f"HTTP Status Code: {r.status_code}")
    print(f"Content-Disposition: {r.headers.get('Content-Disposition')}")
    print()


if __name__ == '__main__':
    register_asset()
    get_image()                         # no Content-Disposition header
    get_image("?filename=%7Bid%7D")     # attachment; filename={customer}_{space}_{asset}.jpg
    get_image("?filename=my-picture")   # unsupported value: ignored, no header
