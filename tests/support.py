"""Shared test-support fakes: FakeProductRepository, make_product, StubChatModel.

Plain importable classes/functions, not pytest fixtures, so any test module can
construct custom instances without being forced through one fixed fixture shape.
"""

from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel

from app.catalog.schemas import Product


class FakeProductRepository:
    """In-memory ProductRepository test double. Structurally satisfies
    app.catalog.repository.ProductRepository — same three async method
    signatures, no inheritance needed (Protocol is structural)."""

    def __init__(self, products: list[Product] | None = None):
        self._products = list(products or [])

    async def search(self, query: str, limit: int = 5) -> list[Product]:
        q = query.lower()
        matches = [
            p
            for p in self._products
            if q in p.name.lower() or q in p.brand.lower() or q in p.category.lower()
        ]
        return matches[:limit]

    async def get_by_id(self, product_id: str) -> Product | None:
        return next((p for p in self._products if p.id == product_id), None)

    async def get_delivery_estimate(self, product_id: str) -> int | None:
        product = await self.get_by_id(product_id)
        return product.delivery_estimate_days if product else None


def make_product(**overrides) -> Product:
    defaults = {
        "id": "1",
        "sku": "SKU-1",
        "name": "Aviator Classic",
        "brand": "Ray-Ban",
        "description": "A classic aviator frame.",
        "price": 99.99,
        "stock": 10,
        "delivery_estimate_days": 3,
        "category": "sunglasses",
    }
    defaults.update(overrides)
    return Product(**defaults)


class StubChatModel(FakeMessagesListChatModel):
    """FakeMessagesListChatModel plus a no-op bind_tools, so it satisfies
    graph.py's `llm.bind_tools(tools)` call. Responses must already carry any
    desired `tool_calls` — this stub never generates them itself."""

    def bind_tools(self, tools, *, tool_choice=None, **kwargs):
        return self
