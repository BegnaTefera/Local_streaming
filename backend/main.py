from __future__ import annotations

import asyncio
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.staticfiles import StaticFiles

from backend.config import settings
from backend.database import close_mongo_connection, connect_to_mongo, ensure_indexes
from backend.routers.movies import router as movies_router
from backend.routers.streaming import router as streaming_router


logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s - %(message)s")


def create_app() -> FastAPI:
    app = FastAPI(title="Local Streaming API", version="1.0.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list(),
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["Accept-Ranges", "Content-Range", "Content-Length"],
    )

    posters_dir = str(settings.posters_path())
    backdrops_dir = str(settings.backdrops_path())

    app.mount("/static/posters", StaticFiles(directory=posters_dir), name="posters")
    app.mount("/static/backdrops", StaticFiles(directory=backdrops_dir), name="backdrops")

    app.include_router(movies_router)
    app.include_router(streaming_router)

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    @app.on_event("startup")
    async def _startup():
        await connect_to_mongo()
        await ensure_indexes()


    @app.on_event("shutdown")
    async def _shutdown():
        await close_mongo_connection()

    return app


app = create_app()
