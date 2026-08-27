from app.agent.tools.search_products import make_search_products_tool
from tests.support import FakeProductRepository, make_product


async def test_search_products_lists_matches_with_name_id_brand_price_currency():
    repository = FakeProductRepository(
        [
            make_product(
                id="1",
                name="Aviator Classic",
                brand="Ray-Ban",
                category="sunglasses",
                price=99.99,
                currency="USD",
            )
        ]
    )
    tool = make_search_products_tool(repository)

    result = await tool.ainvoke({"query": "aviator"})

    assert "Aviator Classic" in result
    assert "1" in result
    assert "Ray-Ban" in result
    assert "99.99" in result
    assert "USD" in result


async def test_search_products_returns_exact_message_when_no_matches():
    repository = FakeProductRepository([])
    tool = make_search_products_tool(repository)

    result = await tool.ainvoke({"query": "nonexistent"})

    assert result == "No matching products found."
