from __future__ import annotations

import os
from math import ceil
from pathlib import Path
from typing import Any, Optional

from bson import ObjectId
from fastapi import HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from backend.config import settings
from backend.models.movie import MoviePublic, PaginatedMovies


def _safe_basename(p: str) -> str:
    return os.path.basename(p.replace("\\", "/"))


def _image_url(kind: str, raw_path: Optional[str]) -> Optional[str]:
    # """
    # Convert stored path/filename into a URL served by our static mounts.
    # Supports:
    #   - absolute path under the configured poster/backdrop dir
    #   - bare filename (e.g. "poster_foo.jpg")
    #   - "posters/<file>" or "backdrops/<file>"
    # """
    if not raw_path:
        return None

    filename = _safe_basename(raw_path)
    if not filename:
        return None

    base_dir = settings.posters_path() if kind == "posters" else settings.backdrops_path()
    file_path = (base_dir / filename).resolve()

    # Only return URL if the file exists under the configured directory.
    try:
        if not file_path.is_relative_to(base_dir):  # py3.11+
            return None
    except Exception:
        # Fallback for older python, though we target 3.11+.
        if str(base_dir).rstrip("\\/") not in str(file_path):
            return None

    if not file_path.exists():
        return None

    return f"/static/{kind}/{filename}"


def _to_public(doc: dict[str, Any]) -> MoviePublic:
    doc = dict(doc)
    doc["id"] = str(doc.get("_id"))
    doc.pop("_id", None)
    doc["poster_url"] = _image_url("posters", doc.get("poster_path"))
    doc["backdrop_url"] = _image_url("backdrops", doc.get("backdrop_path"))
    doc["stream_url"] = f"/stream/{doc['id']}"
    return MoviePublic.model_validate(doc)


class MovieService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.coll = db[settings.mongo_movies_collection]

    async def list_movies(self, page: int, limit: int) -> PaginatedMovies:
        if page < 1 or limit < 1 or limit > 100:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid pagination")

        skip = (page - 1) * limit
        total = await self.coll.count_documents({})
        cursor = self.coll.find({}).sort("title", 1).skip(skip).limit(limit)
        items = [_to_public(d) async for d in cursor]
        pages = ceil(total / limit) if limit else 0
        return PaginatedMovies(items=items, page=page, limit=limit, total=total, pages=pages)

    async def get_by_id(self, movie_id: str) -> MoviePublic:
        try:
            oid = ObjectId(movie_id)
        except Exception:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid movie id")

        doc = await self.coll.find_one({"_id": oid})
        if not doc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Movie not found")
        return _to_public(doc)

    async def by_genre(self, genre: str, page: int, limit: int) -> PaginatedMovies:
        if page < 1 or limit < 1 or limit > 100:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid pagination")

        q = {"genres": genre}
        skip = (page - 1) * limit
        total = await self.coll.count_documents(q)
        cursor = self.coll.find(q).sort("rating", -1).skip(skip).limit(limit)
        items = [_to_public(d) async for d in cursor]
        pages = ceil(total / limit) if limit else 0
        return PaginatedMovies(items=items, page=page, limit=limit, total=total, pages=pages)

    async def top_rated(self, page: int, limit: int) -> PaginatedMovies:
        if page < 1 or limit < 1 or limit > 100:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid pagination")

        q = {}
        skip = (page - 1) * limit
        total = await self.coll.count_documents(q)
        cursor = self.coll.find(q).sort("rating", -1).skip(skip).limit(limit)
        items = [_to_public(d) async for d in cursor]
        pages = ceil(total / limit) if limit else 0
        return PaginatedMovies(items=items, page=page, limit=limit, total=total, pages=pages)

    async def recent(self, page: int, limit: int) -> PaginatedMovies:
        if page < 1 or limit < 1 or limit > 100:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid pagination")

        q = {}
        skip = (page - 1) * limit
        total = await self.coll.count_documents(q)
        cursor = self.coll.find(q).sort("release_date", -1).skip(skip).limit(limit)
        items = [_to_public(d) async for d in cursor]
        pages = ceil(total / limit) if limit else 0
        return PaginatedMovies(items=items, page=page, limit=limit, total=total, pages=pages)

    # async def search(self, q: str, page: int, limit: int) -> PaginatedMovies:
    #     if page < 1 or limit < 1 or limit > 100:
    #         raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid pagination")
    #     if not q.strip():
    #         raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Query is required")

    #     query: dict[str, Any]
    #     # Prefer $text if the index exists; fallback to regex.
    #     query = {"$text": {"$search": q}}

    #     skip = (page - 1) * limit
    #     try:
    #         total = await self.coll.count_documents(query)
    #         cursor = (
    #             self.coll.find(query, {"score": {"$meta": "textScore"}})
    #             .sort([("score", {"$meta": "textScore"})])
    #             .skip(skip)
    #             .limit(limit)
    #         )
    #         items = [_to_public(d) async for d in cursor]
    #     except Exception:
    #         query = {"title": {"$regex": q, "$options": "i"}}
    #         total = await self.coll.count_documents(query)
    #         cursor = self.coll.find(query).sort("rating", -1).skip(skip).limit(limit)
    #         items = [_to_public(d) async for d in cursor]

    #     pages = ceil(total / limit) if limit else 0
    #     return PaginatedMovies(items=items, page=page, limit=limit, total=total, pages=pages)
    
    async def search(self, q: str, page: int, limit: int) -> PaginatedMovies:
        if page < 1 or limit < 1 or limit > 100:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid pagination")

        if not q.strip():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Query is required")

        skip = (page - 1) * limit
        keywords = q.split()

        try:
            query = {
                "$or": [
                    {"$text": {"$search": q}},
                    {"title": {"$regex": q, "$options": "i"}},
                    {"genre": {"$regex": q, "$options": "i"}},
                    {"overview": {"$regex": "|".join(keywords), "$options": "i"}}
                ]
            }

            total = await self.coll.count_documents(query)

            cursor = (
                self.coll.find(query, {"score": {"$meta": "textScore"}})
                .sort([("score", {"$meta": "textScore"}), ("rating", -1)])
                .skip(skip)
                .limit(limit)
            )

            items = [_to_public(d) async for d in cursor]

        except Exception:
            query = {"title": {"$regex": q, "$options": "i"}}
            total = await self.coll.count_documents(query)

            cursor = self.coll.find(query).sort("rating", -1).skip(skip).limit(limit)

            items = [_to_public(d) async for d in cursor]

        pages = ceil(total / limit) if limit else 0

        return PaginatedMovies(
            items=items,
            page=page,
            limit=limit,
            total=total,
            pages=pages
        )