"use client";

import Link from "next/link";

import { absoluteApiUrl } from "../lib/api";
import type { Movie } from "../lib/types";

export function MovieModal({
  movie,
  open,
  onClose,
}: {
  movie: Movie | null;
  open: boolean;
  onClose: () => void;
}) {
  if (!open || !movie) return null;

  const bg = movie.backdrop_url
    ? `url(${absoluteApiUrl(movie.backdrop_url)})`
    : "linear-gradient(135deg, rgba(255,255,255,0.08), rgba(255,255,255,0.02))";

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4"
      role="dialog"
      aria-modal="true"
      onClick={onClose}
    >
      <div
        className="w-full max-w-3xl overflow-hidden rounded-2xl bg-zinc-950 ring-1 ring-white/10"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="relative h-64 w-full bg-cover bg-center " style={{ backgroundImage: bg }}>
          <div className="absolute inset-0 bg-gradient-to-t from-zinc-950 via-zinc-950/40 to-transparent" />
          <button
            type="button"
            onClick={onClose}
            className="absolute right-3 top-3 inline-flex h-9 w-9 items-center justify-center rounded-full bg-black/50 text-white ring-1 ring-white/10 hover:bg-black/70"
            aria-label="Close"
          >
            ✕
          </button>
        </div>

        <div className="-mt-10 space-y-4 p-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h3 className="font-bold tracking-wildest text-4xl text-white md:text-xl z-10">
              {movie.title}
            </h3>
            <div className="text-xs text-white/60 z-10">
              ★ {movie.rating?.toFixed(1) ?? "—"}
            </div>
          </div>

          <div className="flex flex-wrap gap-2 text-xs text-white/60">
            {movie.release_date ? (
              <span className="rounded bg-white/5 px-2 py-1 ring-1 ring-white/10">
                {movie.release_date}
              </span>
            ) : null}
            {movie.runtime ? (
              <span className="rounded bg-white/5 px-2 py-1 ring-1 ring-white/10">
                {movie.runtime} min
              </span>
            ) : null}
            {movie.genres?.length ? (
              <span className="rounded bg-white/5 px-2 py-1 ring-1 ring-white/10">
                {movie.genres.slice(0, 4).join(" • ")}
              </span>
            ) : null}
          </div>

          <p className="text-sm leading-6 text-white/70">
            {movie.overview || "No overview available."}
          </p>

          <div className="flex items-center gap-3 pt-2">
            <Link
              href={`/watch/${movie.id}`}
              className="inline-flex items-center justify-center rounded-lg bg-white px-4 py-2 text-sm font-semibold text-black transition hover:bg-white/90"
            >
              ▶ Play
            </Link>
            <button
              type="button"
              onClick={onClose}
              className="inline-flex items-center justify-center rounded-lg bg-white/10 px-4 py-2 text-sm font-semibold text-white ring-1 ring-white/15 transition hover:bg-white/15"
            >
              Close
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

