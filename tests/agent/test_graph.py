from langchain_core.messages import AIMessage, ToolMessage
from langgraph.checkpoint.memory import MemorySaver

from app.agent.graph import build_graph
from tests.support import FakeProductRepository, StubChatModel, make_product


def _config(thread_id="test-thread"):
    return {"configurable": {"thread_id": thread_id}}


async def test_direct_answer_path_terminates_after_one_agent_step():
    repository = FakeProductRepository([])
    llm = StubChatModel(
        responses=[AIMessage(content="We don't have that in stock.")]
    )
    graph = build_graph(repository, MemorySaver(), llm=llm)

    result = await graph.ainvoke(
        {"messages": [("user", "do you have flying goggles?")]},
        config=_config(),
    )

    messages = result["messages"]
    assert messages[-1].content == "We don't have that in stock."
    assert not any(isinstance(m, ToolMessage) for m in messages)


async def test_tool_call_path_executes_tool_and_loops_back_to_agent():
    repository = FakeProductRepository(
        [make_product(id="1", name="Aviator Classic", brand="Ray-Ban")]
    )
    llm = StubChatModel(
        responses=[
            AIMessage(
                content="",
                tool_calls=[
                    {
                        "name": "search_products",
                        "args": {"query": "aviator"},
                        "id": "call_1",
                    }
                ],
            ),
            AIMessage(content="We have the Aviator Classic in stock."),
        ]
    )
    graph = build_graph(repository, MemorySaver(), llm=llm)

    result = await graph.ainvoke(
        {"messages": [("user", "do you have aviators?")]},
        config=_config(),
    )

    messages = result["messages"]
    tool_messages = [m for m in messages if isinstance(m, ToolMessage)]
    assert len(tool_messages) == 1
    assert "Aviator Classic" in tool_messages[0].content
    assert messages[-1].content == "We have the Aviator Classic in stock."


def test_build_graph_without_llm_constructs_successfully():
    repository = FakeProductRepository([])

    graph = build_graph(repository, MemorySaver())

    assert graph is not None
