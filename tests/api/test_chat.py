from fastapi import FastAPI
from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage

from app.api.routes.chat import router as chat_router


class _FakeGraph:
    def __init__(self, reply: str):
        self._reply = reply
        self.last_input = None
        self.last_config = None

    async def ainvoke(self, input, config=None):
        self.last_input = input
        self.last_config = config
        return {"messages": [AIMessage(content=self._reply)]}


def _make_app(fake_graph: _FakeGraph) -> FastAPI:
    app = FastAPI()
    app.include_router(chat_router)
    app.state.graph = fake_graph
    return app


def test_chat_returns_reply_from_last_message():
    fake_graph = _FakeGraph("We have the Aviator Classic in stock.")
    app = _make_app(fake_graph)
    client = TestClient(app)

    response = client.post(
        "/chat", json={"message": "do you have aviators?", "phone_number": "+15551234567"}
    )

    assert response.status_code == 200
    assert response.json() == {"reply": "We have the Aviator Classic in stock."}


def test_chat_passes_phone_number_as_thread_id():
    fake_graph = _FakeGraph("ok")
    app = _make_app(fake_graph)
    client = TestClient(app)

    client.post("/chat", json={"message": "hi", "phone_number": "+15551234567"})

    assert fake_graph.last_config == {
        "configurable": {"thread_id": "+15551234567"}
    }


def test_chat_missing_message_field_returns_422():
    fake_graph = _FakeGraph("ok")
    app = _make_app(fake_graph)
    client = TestClient(app)

    response = client.post("/chat", json={"phone_number": "+15551234567"})

    assert response.status_code == 422


def test_chat_missing_phone_number_field_returns_422():
    fake_graph = _FakeGraph("ok")
    app = _make_app(fake_graph)
    client = TestClient(app)

    response = client.post("/chat", json={"message": "hi"})

    assert response.status_code == 422
