from fastapi import FastAPI
from dotenv import load_dotenv # Must be before the router
load_dotenv(".env") # This stores all the values in the .env files in the system

from routes import base

app = FastAPI()

app.include_router(base.base_router)