from bson import ObjectId

from app.catalog.mongo_repository import MongoProductRepository
from app.catalog.schemas import Product


class _StubCollection:
    def __init__(self, find_result=None, find_one_result=None):
        self._find_result = find_result or []
        self._find_one_result = find_one_result

    def find(self, filter):
        return self

    def limit(self, n):
        return self

    async def to_list(self, length):
        return self._find_result

    async def find_one(self, filter, projection=None):
        return self._find_one_result


def _raw_doc(**overrides):
    doc = {
        "_id": ObjectId(),
        "sku": "SKU-1",
        "name": "Aviator Classic",
        "brand": "Ray-Ban",
        "description": "A classic aviator frame.",
        "price": 99.99,
        "stock": 10,
        "delivery_estimate_days": 3,
        "category": "sunglasses",
    }
    doc.update(overrides)
    return doc


def test_to_object_id_returns_matching_object_id_for_valid_id():
    valid_id = str(ObjectId())

    result = MongoProductRepository._to_object_id(valid_id)

    assert result == ObjectId(valid_id)


def test_to_object_id_returns_none_for_invalid_id():
    result = MongoProductRepository._to_object_id("not-a-valid-object-id")

    assert result is None


def test_to_product_maps_object_id_to_str():
    raw_id = ObjectId()
    doc = _raw_doc(_id=raw_id)

    product = MongoProductRepository._to_product(doc)

    assert isinstance(product, Product)
    assert product.id == str(raw_id)
    assert not isinstance(product.id, ObjectId)


async def test_search_returns_products_from_stubbed_collection():
    doc = _raw_doc()
    repository = MongoProductRepository({"products": _StubCollection(find_result=[doc])})

    results = await repository.search("aviator")

    assert len(results) == 1
    assert results[0].id == str(doc["_id"])
    assert results[0].name == "Aviator Classic"


async def test_get_by_id_returns_product_for_valid_id():
    doc = _raw_doc()
    repository = MongoProductRepository(
        {"products": _StubCollection(find_one_result=doc)}
    )

    product = await repository.get_by_id(str(doc["_id"]))

    assert product is not None
    assert product.id == str(doc["_id"])


async def test_get_by_id_returns_none_for_invalid_id():
    # A syntactically invalid id becomes {"_id": None} in the query; a real
    # collection with no such document returns nothing, which the stub
    # mirrors by returning find_one_result=None regardless of filter shape.
    repository = MongoProductRepository(
        {"products": _StubCollection(find_one_result=None)}
    )

    product = await repository.get_by_id("not-a-valid-object-id")

    assert product is None


async def test_get_delivery_estimate_returns_int_from_stubbed_collection():
    repository = MongoProductRepository(
        {"products": _StubCollection(find_one_result={"delivery_estimate_days": 5})}
    )

    days = await repository.get_delivery_estimate(str(ObjectId()))

    assert days == 5


async def test_get_delivery_estimate_returns_none_when_no_document():
    repository = MongoProductRepository(
        {"products": _StubCollection(find_one_result=None)}
    )

    days = await repository.get_delivery_estimate(str(ObjectId()))

    assert days is None
