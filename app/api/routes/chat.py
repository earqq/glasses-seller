from fastapi import APIRouter, Request
from langchain_core.messages import HumanMessage
from pydantic import BaseModel

router = APIRouter()


class ChatRequest(BaseModel):
    message: str
    phone_number: str


class ChatResponse(BaseModel):
    reply: str


@router.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest, request: Request) -> ChatResponse:
    graph = request.app.state.graph
    result = await graph.ainvoke(
        {"messages": [HumanMessage(content=payload.message)]},
        config={"configurable": {"thread_id": payload.phone_number}},
    )
    reply = result["messages"][-1].content
    return ChatResponse(reply=reply)
