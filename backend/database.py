from __future__ import annotations

import logging
from typing import Optional

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from backend.config import settings

logger = logging.getLogger(__name__)

_client: Optional[AsyncIOMotorClient] = None
_db: Optional[AsyncIOMotorDatabase] = None


async def connect_to_mongo() -> None:
    global _client, _db

    if _client is not None and _db is not None:
        return

    _client = AsyncIOMotorClient(settings.mongo_uri)
    _db = _client[settings.mongo_db_name]
    logger.info("Connected to MongoDB db=%s", settings.mongo_db_name)


async def close_mongo_connection() -> None:
    global _client, _db

    if _client is not None:
        _client.close()
    _client = None
    _db = None
    logger.info("Closed MongoDB connection")


def get_db() -> AsyncIOMotorDatabase:
    if _db is None:
        raise RuntimeError("Database not initialized. Did you forget to start the app?")
    return _db


async def ensure_indexes() -> None:
    """
    Ensure required indexes exist on the `movies` collection.
    Required:
      - title
      - genres
      - tmdb_id
      - file_path (unique)
    """
    db = get_db()
    coll = db[settings.mongo_movies_collection]

    await coll.create_index([("title", 1)], name="title_1")
    await coll.create_index([("genres", 1)], name="genres_1")
    await coll.create_index([("tmdb_id", 1)], name="tmdb_id_1")
    await coll.create_index([("file_path", 1)], name="file_path_1", unique=True)

    # Optional: improves /movies/search without regex scanning
    await coll.create_index([("title", "text")], name="title_text")

    logger.info("Ensured MongoDB indexes on collection=%s", settings.mongo_movies_collection)
