from __future__ import annotations

from typing import Optional

from pydantic import BaseModel


class MoviePublic(BaseModel):
    id: str

    title: str
    original_title: Optional[str] = None
    overview: Optional[str] = None
    rating: Optional[float] = None
    release_date: Optional[str] = None
    genres: list[str] = []
    runtime: Optional[int] = None

    poster_path: Optional[str] = None
    backdrop_path: Optional[str] = None

    file_name: Optional[str] = None
    file_path: str
    file_size_mb: Optional[float] = None
    tmdb_id: Optional[int] = None

    # Derived URLs returned by the API for convenience.
    poster_url: Optional[str] = None
    backdrop_url: Optional[str] = None
    stream_url: str


class PaginatedMovies(BaseModel):
    items: list[MoviePublic]
    # related: list[MoviePublic] = []   # default empty so old callers don't break
    page: int
    limit: int
    total: int
    pages: int