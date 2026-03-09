from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from motor.motor_asyncio import AsyncIOMotorDatabase

from backend.database import get_db
from backend.models.movie import MoviePublic, PaginatedMovies
from backend.services.movie_service import MovieService


router = APIRouter(prefix="/movies", tags=["movies"])


def _svc(db: AsyncIOMotorDatabase = Depends(get_db)) -> MovieService:
    return MovieService(db)


@router.get("", response_model=PaginatedMovies)
async def list_movies(
    page: int = Query(1, ge=1),
    limit: int = Query(24, ge=1, le=100),
    svc: MovieService = Depends(_svc),
) -> PaginatedMovies:
    return await svc.list_movies(page=page, limit=limit)


@router.get("/top-rated", response_model=PaginatedMovies)
async def top_rated(
    page: int = Query(1, ge=1),
    limit: int = Query(24, ge=1, le=100),
    svc: MovieService = Depends(_svc),
) -> PaginatedMovies:
    return await svc.top_rated(page=page, limit=limit)


@router.get("/recent", response_model=PaginatedMovies)
async def recent(
    page: int = Query(1, ge=1),
    limit: int = Query(24, ge=1, le=100),
    svc: MovieService = Depends(_svc),
) -> PaginatedMovies:
    return await svc.recent(page=page, limit=limit)


@router.get("/genre/{genre}", response_model=PaginatedMovies)
async def by_genre(
    genre: str,
    page: int = Query(1, ge=1),
    limit: int = Query(24, ge=1, le=100),
    svc: MovieService = Depends(_svc),
) -> PaginatedMovies:
    return await svc.by_genre(genre=genre, page=page, limit=limit)


@router.get("/search", response_model=PaginatedMovies)
async def search(
    q: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    limit: int = Query(24, ge=1, le=100),
    svc: MovieService = Depends(_svc),
) -> PaginatedMovies:
    return await svc.search(q=q, page=page, limit=limit)


@router.get("/{id}", response_model=MoviePublic)
async def get_movie(id: str, svc: MovieService = Depends(_svc)) -> MoviePublic:
    return await svc.get_by_id(id)

