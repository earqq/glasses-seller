from langchain_core.tools import tool

from app.catalog.repository import ProductRepository


def make_get_product_details_tool(repository: ProductRepository):
    @tool
    async def get_product_details(product_id: str) -> str:
        """Get full details for one specific product by its id.

        Use this after search_products (or once you already know a
        product's id) to answer questions about a specific glasses model:
        price, stock, description, brand, category, or images.
        """
        product = await repository.get_by_id(product_id)
        if product is None:
            return "No product found with that id."
        return (
            f"{product.name} ({product.brand})\n"
            f"Price: {product.price} {product.currency}\n"
            f"Stock: {product.stock}\n"
            f"Category: {product.category}\n"
            f"Description: {product.description}\n"
            f"Images: {', '.join(product.images) if product.images else 'none'}"
        )

    return get_product_details
