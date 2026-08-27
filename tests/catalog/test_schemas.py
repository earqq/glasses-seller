import pytest
from pydantic import ValidationError

from app.catalog.schemas import Product

BASE_FIELDS = {
    "sku": "SKU-1",
    "name": "Aviator Classic",
    "brand": "Ray-Ban",
    "description": "A classic aviator frame.",
    "price": 99.99,
    "stock": 10,
    "delivery_estimate_days": 3,
    "category": "sunglasses",
}


def test_product_constructed_via_alias_id_reflects_id_field():
    product = Product(_id="abc123", **BASE_FIELDS)

    assert product.id == "abc123"


def test_product_constructed_via_field_name_succeeds():
    product = Product(id="abc123", **BASE_FIELDS)

    assert product.id == "abc123"


def test_product_defaults_currency_images_attributes():
    product = Product(_id="abc123", **BASE_FIELDS)

    assert product.currency == "USD"
    assert product.images == []
    assert product.attributes == {}


def test_product_missing_required_field_raises():
    fields = dict(BASE_FIELDS)
    del fields["sku"]

    with pytest.raises(ValidationError):
        Product(_id="abc123", **fields)
