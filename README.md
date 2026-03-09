# Local Streaming (Netflix-style) — Next.js + FastAPI + MongoDB

Single-user, local-only streaming site (no auth).

## Folder layout

- `backend/`: FastAPI + Motor (async MongoDB)
- `frontend/`: Next.js App Router + TypeScript + Tailwind + Axios
- `movies/`, `posters/`, `backdrops/`: local storage (or point to external folders via `.env`)

### Environment variables

Backend reads from the repo-root `.env`.

Create/update `./.env` (or copy from `.env.example`):

- **`MONGO_URI`**: e.g. `mongodb://localhost:27017`
- **`MONGO_DB_NAME`**: default `movies_db`
- **`MOVIES_DIR`**: directory containing your movie files (must match `file_path` in Mongo)
- **`POSTERS_DIR`**: directory containing poster images
- **`BACKDROPS_DIR`**: directory containing backdrop images
- **`CORS_ORIGINS`**: default `http://localhost:3000`

Frontend reads `frontend/.env.local`:

- **`NEXT_PUBLIC_API_BASE_URL`**: default `http://localhost:8000`

### Run MongoDB (local)

Make sure MongoDB is running locally and your `movies` collection exists in the configured DB.

### Run backend (FastAPI)

From repo root:

```bash
python -m pip install -r backend/requirements.txt
python -m uvicorn backend.main:app --reload --port 8000
```

On startup the backend ensures indexes on the `movies` collection:
  `title`
  `genres`
  `tmdb_id`
  `file_path` (unique)

### Run frontend (Next.js)

```bash
cd frontend
npm i
copy .env.local.example .env.local
npm run dev
```

Open `http://localhost:3000`.

### Notes

- **Streaming**: `GET /stream/{movie_id}` supports HTTP `Range` for seeking.
- **Images**: posters/backdrops are served from:
  - `/static/posters/<filename>`
  - `/static/backdrops/<filename>`
- If your MongoDB documents store absolute image paths (e.g. `D:\Movies\posters\...`), set `POSTERS_DIR` / `BACKDROPS_DIR` to those folders so the API can resolve them to static URLs.
  