"""FastAPI main application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from contextlib import asynccontextmanager
import logging
from app.database.mongo import init_mongo
from app.routers import events, registrations, sessions, checkins, speakers, feedback, auth
from app.database.postgres import engine, Base

import app.models
from app.models.user_model import User

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Creating PostgreSQL tables...")
    Base.metadata.create_all(bind=engine)

    logger.info("Connecting MongoDB...")
    await init_mongo()

    logger.info("Database initialized successfully")
    yield
    logger.info("Application shutting down...")


app = FastAPI(
    title="EventPulse API",
    description="Conference and Multi-Session Event Management Portal",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )

    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT"
        }
    }

    openapi_schema["security"] = [{"BearerAuth": []}]

    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


app.include_router(auth.router)
app.include_router(events.router)
app.include_router(registrations.router)
app.include_router(sessions.router)
app.include_router(checkins.router)
app.include_router(speakers.router)
app.include_router(feedback.router)


@app.get("/")
async def root():
    return {
        "message": "EventPulse API - Conference Management Platform",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "Server is running"}


@app.get("/api/v1/docs")
async def docs():
    return {
        "message": "API Documentation",
        "docs": "/docs",
        "redoc": "/redoc",
        "openapi": "/openapi.json"
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )