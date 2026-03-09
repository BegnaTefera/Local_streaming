from __future__ import annotations

import mimetypes
import os
import re
from pathlib import Path
from typing import AsyncIterator, Optional, Tuple

import aiofiles
from fastapi import HTTPException, status
from starlette.responses import StreamingResponse

from backend.config import settings


_RANGE_RE = re.compile(r"bytes=(\d+)-(\d+)?")


def _guess_content_type(file_path: str) -> str:
    mime, _ = mimetypes.guess_type(file_path)
    if mime:
        return mime

    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".mkv":
        return "video/x-matroska"
    if ext == ".avi":
        return "video/x-msvideo"
    return "application/octet-stream"


def _validate_movie_path(file_path: str) -> Path:
    movie = Path(file_path).expanduser().resolve()
    base = settings.movies_path()

    try:
        if not movie.is_relative_to(base):  # py3.11+
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="File path not allowed")
    except Exception:
        # fallback (best-effort)
        if str(base).rstrip("\\/") not in str(movie):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="File path not allowed")

    return movie


def _parse_range(range_header: Optional[str], file_size: int) -> Optional[Tuple[int, int]]:
    if not range_header:
        return None

    m = _RANGE_RE.match(range_header.strip())
    if not m:
        return None

    start = int(m.group(1))
    end = int(m.group(2)) if m.group(2) is not None else file_size - 1

    if start < 0 or end < start or start >= file_size:
        raise HTTPException(status_code=status.HTTP_416_REQUESTED_RANGE_NOT_SATISFIABLE, detail="Invalid range")

    end = min(end, file_size - 1)
    return start, end


async def _file_iterator(path: Path, start: int, end: int, chunk_size: int) -> AsyncIterator[bytes]:
    remaining = end - start + 1

    async with aiofiles.open(path, "rb") as f:
        await f.seek(start)
        while remaining > 0:
            to_read = min(chunk_size, remaining)
            data = await f.read(to_read)
            if not data:
                break
            remaining -= len(data)
            yield data


def build_stream_response(file_path: str, range_header: Optional[str]) -> StreamingResponse:
    movie_path = _validate_movie_path(file_path)
    if not movie_path.exists() or not movie_path.is_file():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video file not found")

    file_size = movie_path.stat().st_size
    byte_range = _parse_range(range_header, file_size)
    content_type = _guess_content_type(str(movie_path))

    headers = {
        "Accept-Ranges": "bytes",
        "Content-Type": content_type,
    }

    if byte_range is None:
        headers["Content-Length"] = str(file_size)
        return StreamingResponse(
            _file_iterator(movie_path, 0, file_size - 1, settings.stream_chunk_size),
            status_code=status.HTTP_200_OK,
            headers=headers,
            media_type=content_type,
        )

    start, end = byte_range
    content_length = end - start + 1
    headers.update(
        {
            "Content-Range": f"bytes {start}-{end}/{file_size}",
            "Content-Length": str(content_length),
        }
    )
    return StreamingResponse(
        _file_iterator(movie_path, start, end, settings.stream_chunk_size),
        status_code=status.HTTP_206_PARTIAL_CONTENT,
        headers=headers,
        media_type=content_type,
    )

