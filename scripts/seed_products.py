import asyncio

from motor.motor_asyncio import AsyncIOMotorClient

from app.core.config import settings

SAMPLE_PRODUCTS = [
    {
        "sku": "RB-AVIATOR-GLD",
        "name": "Ray-Ban Aviator Classic",
        "brand": "Ray-Ban",
        "description": "Iconic aviator sunglasses with a gold metal frame and green lenses.",
        "price": 163.0,
        "currency": "USD",
        "stock": 25,
        "images": ["https://example.com/images/rb-aviator-gold.jpg"],
        "delivery_estimate_days": 3,
        "category": "sunglasses",
        "attributes": {"frame_color": "gold", "lens_color": "green"},
    },
    {
        "sku": "OAK-HOLBROOK-BLK",
        "name": "Oakley Holbrook",
        "brand": "Oakley",
        "description": "Sporty square sunglasses with a matte black frame, popular for outdoor activities.",
        "price": 148.0,
        "currency": "USD",
        "stock": 40,
        "images": ["https://example.com/images/oakley-holbrook-black.jpg"],
        "delivery_estimate_days": 2,
        "category": "sunglasses",
        "attributes": {"frame_color": "black", "lens_color": "grey"},
    },
    {
        "sku": "WP-PERCEY-TORT",
        "name": "Warby Parker Percey Reading Glasses",
        "brand": "Warby Parker",
        "description": "Lightweight tortoise-shell reading glasses, +1.5 magnification.",
        "price": 95.0,
        "currency": "USD",
        "stock": 60,
        "images": ["https://example.com/images/wp-percey-tortoise.jpg"],
        "delivery_estimate_days": 4,
        "category": "reading glasses",
        "attributes": {"frame_color": "tortoise", "magnification": "+1.5"},
    },
    {
        "sku": "GC-BLUE-CLR",
        "name": "GlassesCo Blue Light Blockers",
        "brand": "GlassesCo",
        "description": "Affordable clear-frame blue light blocking glasses for screen use.",
        "price": 29.0,
        "currency": "USD",
        "stock": 100,
        "images": ["https://example.com/images/gc-bluelight-clear.jpg"],
        "delivery_estimate_days": 5,
        "category": "blue light glasses",
        "attributes": {"frame_color": "clear"},
    },
]


async def seed() -> None:
    client = AsyncIOMotorClient(settings.mongodb_uri)
    db = client[settings.mongodb_db_name]
    collection = db["products"]

    await collection.create_index([("name", "text"), ("description", "text")])

    await collection.delete_many({})
    result = await collection.insert_many(SAMPLE_PRODUCTS)

    print(f"Inserted {len(result.inserted_ids)} products.")
    client.close()


if __name__ == "__main__":
    asyncio.run(seed())
