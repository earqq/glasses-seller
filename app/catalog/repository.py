from typing import Protocol

from app.catalog.schemas import Product


class ProductRepository(Protocol):
    async def search(self, query: str, limit: int = 5) -> list[Product]: ...

    async def get_by_id(self, product_id: str) -> Product | None: ...

    async def get_delivery_estimate(self, product_id: str) -> int | None: ...
