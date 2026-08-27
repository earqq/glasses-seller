from app.agent.tools.get_delivery_estimate import make_get_delivery_estimate_tool
from tests.support import FakeProductRepository, make_product


async def test_get_delivery_estimate_singular_day():
    repository = FakeProductRepository([make_product(id="1", delivery_estimate_days=1)])
    tool = make_get_delivery_estimate_tool(repository)

    result = await tool.ainvoke({"product_id": "1"})

    assert result == "Estimated delivery: 1 day."


async def test_get_delivery_estimate_plural_days():
    repository = FakeProductRepository([make_product(id="1", delivery_estimate_days=5)])
    tool = make_get_delivery_estimate_tool(repository)

    result = await tool.ainvoke({"product_id": "1"})

    assert result == "Estimated delivery: 5 days."


async def test_get_delivery_estimate_returns_exact_message_when_not_found():
    repository = FakeProductRepository([])
    tool = make_get_delivery_estimate_tool(repository)

    result = await tool.ainvoke({"product_id": "missing"})

    assert result == "No delivery estimate found for that product."
