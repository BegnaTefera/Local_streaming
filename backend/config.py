from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=str(ROOT_DIR / ".env"), extra="ignore")

    mongo_uri: str = "mongodb://localhost:27017"
    mongo_db_name: str = "movies_db"
    mongo_movies_collection: str = "movies"

    movies_dir: str = str(ROOT_DIR / "movies")
    posters_dir: str = str(ROOT_DIR / "posters")
    backdrops_dir: str = str(ROOT_DIR / "backdrops")

    cors_origins: str = "http://localhost:3000"
    stream_chunk_size: int = 1024 * 1024

    def posters_path(self) -> Path:
        return Path(self.posters_dir).expanduser().resolve()

    def backdrops_path(self) -> Path:
        return Path(self.backdrops_dir).expanduser().resolve()

    def movies_path(self) -> Path:
        return Path(self.movies_dir).expanduser().resolve()

    def cors_origin_list(self) -> list[str]:
        # comma-separated env var: "http://localhost:3000,http://127.0.0.1:3000"
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
