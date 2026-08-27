from app.agent.tools.get_product_details import make_get_product_details_tool
from tests.support import FakeProductRepository, make_product


async def test_get_product_details_includes_all_fields_when_found():
    repository = FakeProductRepository(
        [
            make_product(
                id="1",
                name="Aviator Classic",
                brand="Ray-Ban",
                price=99.99,
                currency="USD",
                stock=10,
                category="sunglasses",
                description="A classic aviator frame.",
                images=["http://example.com/img1.jpg"],
            )
        ]
    )
    tool = make_get_product_details_tool(repository)

    result = await tool.ainvoke({"product_id": "1"})

    assert "Aviator Classic" in result
    assert "Ray-Ban" in result
    assert "99.99" in result
    assert "10" in result
    assert "sunglasses" in result
    assert "A classic aviator frame." in result
    assert "http://example.com/img1.jpg" in result


async def test_get_product_details_returns_exact_message_when_not_found():
    repository = FakeProductRepository([])
    tool = make_get_product_details_tool(repository)

    result = await tool.ainvoke({"product_id": "missing"})

    assert result == "No product found with that id."
