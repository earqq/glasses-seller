from bson import ObjectId
from bson.errors import InvalidId
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.catalog.schemas import Product


class MongoProductRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self._collection = db["products"]

    async def search(self, query: str, limit: int = 5) -> list[Product]:
        cursor = self._collection.find(
            {"$text": {"$search": query}}
        ).limit(limit)
        docs = await cursor.to_list(length=limit)
        return [self._to_product(doc) for doc in docs]

    async def get_by_id(self, product_id: str) -> Product | None:
        doc = await self._collection.find_one({"_id": self._to_object_id(product_id)})
        return self._to_product(doc) if doc else None

    async def get_delivery_estimate(self, product_id: str) -> int | None:
        doc = await self._collection.find_one(
            {"_id": self._to_object_id(product_id)},
            {"delivery_estimate_days": 1},
        )
        return doc["delivery_estimate_days"] if doc else None

    @staticmethod
    def _to_object_id(product_id: str) -> ObjectId | None:
        try:
            return ObjectId(product_id)
        except InvalidId:
            return None

    @staticmethod
    def _to_product(doc: dict) -> Product:
        doc["_id"] = str(doc["_id"])
        return Product(**doc)
