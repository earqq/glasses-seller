from pydantic import BaseModel, Field


class Product(BaseModel):
    model_config = {"populate_by_name": True}

    id: str = Field(alias="_id")
    sku: str
    name: str
    brand: str
    description: str
    price: float
    currency: str = "USD"
    stock: int
    images: list[str] = []
    delivery_estimate_days: int
    category: str
    attributes: dict[str, str] = {}
