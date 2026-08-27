import typing

from langgraph.graph.message import add_messages

from app.agent.state import AgentState


def test_agent_state_messages_field_carries_add_messages_reducer():
    hints = typing.get_type_hints(AgentState, include_extras=True)
    messages_hint = hints["messages"]

    metadata = getattr(messages_hint, "__metadata__", ())
    assert add_messages in metadata
