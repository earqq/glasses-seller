from langchain_core.tools import tool

from app.catalog.repository import ProductRepository


def make_get_delivery_estimate_tool(repository: ProductRepository):
    @tool
    async def get_delivery_estimate(product_id: str) -> str:
        """Get the estimated delivery time, in days, for one specific product.

        Use this when the customer asks how long shipping/delivery will
        take for a product whose id you already know.
        """
        days = await repository.get_delivery_estimate(product_id)
        if days is None:
            return "No delivery estimate found for that product."
        return f"Estimated delivery: {days} day{'s' if days != 1 else ''}."

    return get_delivery_estimate
