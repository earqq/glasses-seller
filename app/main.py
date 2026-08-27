from contextlib import asynccontextmanager

from fastapi import FastAPI
from langgraph.checkpoint.mongodb import MongoDBSaver
from motor.motor_asyncio import AsyncIOMotorClient

from app.agent.graph import build_graph
from app.api.routes.chat import router as chat_router
from app.catalog.mongo_repository import MongoProductRepository
from app.core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    client = AsyncIOMotorClient(settings.mongodb_uri)
    db = client[settings.mongodb_db_name]
    repository = MongoProductRepository(db)

    with MongoDBSaver.from_conn_string(
        settings.mongodb_uri, db_name=settings.mongodb_db_name
    ) as checkpointer:
        app.state.graph = build_graph(repository, checkpointer)
        yield

    client.close()


app = FastAPI(lifespan=lifespan)
app.include_router(chat_router)
