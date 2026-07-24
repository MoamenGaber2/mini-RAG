from fastapi import FastAPI, APIRouter
import os

base_router = APIRouter(
    prefix="/api/v1", # This will make all the routes must have this prefix before them
    tags=["api_v1"],
)

@base_router.get("/")
async def welcome(): # async matters in performance
    app_name = os.getenv("APP_NAME")
    app_version = os.getenv("APP_VERSION")
    return {
        "app_name" : app_name,
        "app_version": app_version,
    }
