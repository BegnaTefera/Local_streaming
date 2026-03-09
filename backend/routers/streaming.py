from __future__ import annotations

from fastapi import APIRouter, Depends, Header
from motor.motor_asyncio import AsyncIOMotorDatabase

from backend.database import get_db
from backend.services.movie_service import MovieService
from backend.services.stream_service import build_stream_response


router = APIRouter(tags=["streaming"])


def _svc(db: AsyncIOMotorDatabase = Depends(get_db)) -> MovieService:
    return MovieService(db)


@router.get("/stream/{movie_id}")
async def stream_movie(
    movie_id: str,
    range: str | None = Header(default=None, alias="Range"),
    svc: MovieService = Depends(_svc),
):
    movie = await svc.get_by_id(movie_id)
    return build_stream_response(movie.file_path, range_header=range)

