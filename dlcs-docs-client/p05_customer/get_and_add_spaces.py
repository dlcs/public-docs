import settings
from iiif_cs import get_cloud_services_resource, post_resource, pprint


def get_spaces():
    path = f"/customers/{settings.IIIF_CS_CUSTOMER_ID}/spaces"
    spaces = get_cloud_services_resource(path).json()
    print("GET returned:")
    pprint(spaces)
    print()


# The platform assigns the id of a space created by POST. Supplying an id in
# the body - whether or not a space with that id exists - is a 400 Bad Request.
def post_space_with_id():
    space = {
        "id": 2999,
        "name": "Space 2999"
    }
    path = f"/customers/{settings.IIIF_CS_CUSTOMER_ID}/spaces"
    r = post_resource(path, space)
    print("POST with an id returned:")
    pprint(r.json())
    print()


# NB you'll need to modify these if you run more than once
def create_space():
    space = {
        "name": "A new space created now"
    }
    path = f"/customers/{settings.IIIF_CS_CUSTOMER_ID}/spaces"
    new_space = post_resource(path, space).json()
    print("POST returned:")
    pprint(new_space)
    print()


if __name__ == '__main__':
    get_spaces()
    post_space_with_id()   # 400
    # create_space()