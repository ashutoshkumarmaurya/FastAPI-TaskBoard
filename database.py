import os
from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/taskboard_db")

_client: Optional[AsyncIOMotorClient] = None

def get_client():
    global _client
    if _client is None:
        _client = AsyncIOMotorClient(MONGODB_URI)
    return _client

def get_db():
    client = get_client()
    try:
        return client.get_default_database()
    except Exception:
        # fallback db name
        return client["taskboard_db"]
