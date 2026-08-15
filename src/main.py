from fastapi import FastAPI
from routes import base, data
from pymongo import AsyncMongoClient
from helpers.config import get_settings
from contextlib import asynccontextmanager
from stores.llm.LLMProviderFactory import LLMProviderFactory

@asynccontextmanager
async def start_up_db_client(app: FastAPI):
    settings = get_settings()

    app.mongo_conn = AsyncMongoClient(settings.MONGODB_URL)
    app.db_client = app.mongo_conn[settings.MONGODB_DATABASE]

    llm_provider_factory = LLMProviderFactory(settings)

    app.generation_client = llm_provider_factory.create(settings.GENERATION_BACKEND)
    app.generation_client.set_generation_model(model_id= settings.GENERATION_MODEL_ID)

    app.embedding_client = llm_provider_factory.create(settings.EMBEDDING_BACKEND)
    app.embedding_client.set_embedding_model(model_id= settings.EMBEDDING_MODEL_ID,
                                             embedding_size= settings.EMBEDDING_MODEL_SIZE)
    yield

    await app.mongo_conn.close()

app = FastAPI(lifespan=start_up_db_client)

app.include_router(base.base_router)
app.include_router(data.data_router)
