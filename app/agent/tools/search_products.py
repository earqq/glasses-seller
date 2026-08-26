from langchain_core.tools import tool

from app.catalog.repository import ProductRepository


def make_search_products_tool(repository: ProductRepository):
    @tool
    async def search_products(query: str) -> str:
        """Search the glasses catalog by description, brand, or category.

        Use this when the customer describes what they're looking for in
        general terms (e.g. "aviators", "cheap reading glasses", "Ray-Ban")
        rather than naming one specific, already-identified product.
        """
        products = await repository.search(query)
        if not products:
            return "No matching products found."
        return "\n".join(
            f"- {p.name} (id: {p.id}, brand: {p.brand}, price: {p.price} {p.currency})"
            for p in products
        )

    return search_products
