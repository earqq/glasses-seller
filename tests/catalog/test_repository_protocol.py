import inspect

from app.catalog.mongo_repository import MongoProductRepository
from app.catalog.repository import ProductRepository
from tests.support import FakeProductRepository

PROTOCOL_METHODS = ("search", "get_by_id", "get_delivery_estimate")


def test_mongo_product_repository_matches_protocol_shape():
    for name in PROTOCOL_METHODS:
        assert hasattr(MongoProductRepository, name)
        assert inspect.iscoroutinefunction(getattr(MongoProductRepository, name))
        assert hasattr(ProductRepository, name)


def test_fake_product_repository_matches_protocol_shape():
    for name in PROTOCOL_METHODS:
        assert hasattr(FakeProductRepository, name)
        assert inspect.iscoroutinefunction(getattr(FakeProductRepository, name))
        assert hasattr(ProductRepository, name)
