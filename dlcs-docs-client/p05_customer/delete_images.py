import settings
from settings import docs_space_id, docs_space_name
from iiif_cs import get_cloud_services_resource, put_resource, post_resource
from p06_space.ensure_space import ensure_space

# Two throwaway assets to register and then delete in one request
asset_ids = ["bulk-delete-1", "bulk-delete-2"]


def register_two_assets(space_id=docs_space_id):
    """PUT two assets so there is something to bulk-delete."""
    ensure_space(space_id, docs_space_name)
    for asset_id in asset_ids:
        asset = {
            "mediaType": "image/jpeg",
            "origin": "https://dlcs.github.io/public-docs/doc_fixtures/rusty-boat.jpg"
        }
        path = f"/customers/{settings.IIIF_CS_CUSTOMER_ID}/spaces/{space_id}/images/{asset_id}"
        r = put_resource(path, asset)
        print(f"PUT {asset_id} returned status: {r.status_code}")
        print()


def delete_images(space_id=docs_space_id):
    """POST a collection to /customers/{customer}/deleteImages. Each member names an
    asset by its full id (customer/space/asset). The assets can be in different spaces."""
    path = f"/customers/{settings.IIIF_CS_CUSTOMER_ID}/deleteImages"
    body = {
        "@context": "http://www.w3.org/ns/hydra/context.jsonld",
        "@type": "Collection",
        "member": [
            {"id": f"{settings.IIIF_CS_CUSTOMER_ID}/{space_id}/{asset_id}"}
            for asset_id in asset_ids
        ]
    }
    r = post_resource(path, body)
    print(f"POST deleteImages returned status: {r.status_code}")
    print()


def get_asset_status(asset_id, space_id=docs_space_id):
    """GET an asset and report the status - 404 once deleted."""
    path = f"/customers/{settings.IIIF_CS_CUSTOMER_ID}/spaces/{space_id}/images/{asset_id}"
    r = get_cloud_services_resource(path)
    print(f"GET {asset_id} returned status: {r.status_code}")
    print()


if __name__ == '__main__':
    register_two_assets()
    for asset_id in asset_ids:
        get_asset_status(asset_id)   # 200

    delete_images()                  # 204

    for asset_id in asset_ids:
        get_asset_status(asset_id)   # 404
