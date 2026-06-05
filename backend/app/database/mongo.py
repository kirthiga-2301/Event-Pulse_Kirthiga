import os
from pathlib import Path

from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie

from app.models.feedback_model import Feedback


BASE_DIR = Path(__file__).resolve().parent.parent.parent
ENV_PATH = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_PATH)

MONGO_URL = os.getenv("MONGO_URL")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME") or os.getenv("DB_NAME")

if not MONGO_URL:
    raise RuntimeError("MONGO_URL missing in .env file")

if not MONGO_DB_NAME:
    raise RuntimeError("MONGO_DB_NAME or DB_NAME missing in .env file")

client = AsyncIOMotorClient(MONGO_URL)
mongo_db = client[MONGO_DB_NAME]


async def init_mongo():
    await init_beanie(
        database=mongo_db,
        document_models=[Feedback]
    )