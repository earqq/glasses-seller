from langchain_anthropic import ChatAnthropic
from langchain_core.messages import SystemMessage
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from app.agent.prompts import SYSTEM_PROMPT
from app.agent.state import AgentState
from app.agent.tools.get_delivery_estimate import make_get_delivery_estimate_tool
from app.agent.tools.get_product_details import make_get_product_details_tool
from app.agent.tools.search_products import make_search_products_tool
from app.catalog.repository import ProductRepository
from app.core.config import settings


def build_graph(repository: ProductRepository, checkpointer):
    tools = [
        make_search_products_tool(repository),
        make_get_product_details_tool(repository),
        make_get_delivery_estimate_tool(repository),
    ]

    llm = ChatAnthropic(
        model="claude-sonnet-5",
        api_key=settings.anthropic_api_key,
    ).bind_tools(tools)

    async def agent_node(state: AgentState) -> dict:
        messages = [SystemMessage(SYSTEM_PROMPT), *state["messages"]]
        response = await llm.ainvoke(messages)
        return {"messages": [response]}

    graph = StateGraph(AgentState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", ToolNode(tools))

    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", tools_condition)
    graph.add_edge("tools", "agent")

    return graph.compile(checkpointer=checkpointer)
