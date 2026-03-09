"use client";

import Link from "next/link";

import { absoluteApiUrl } from "../lib/api";
import type { Movie } from "../lib/types";

export function Hero({ movie, onOpen }: { movie: Movie; onOpen: () => void }) {
  const bg = movie.backdrop_url
    ? `url(${absoluteApiUrl(movie.backdrop_url)})`
    : "linear-gradient(135deg, rgba(255,255,255,0.08), rgba(255,255,255,0.02))";

  return (
    <section className="relative overflow-hidden rounded-2xl ring-1 ring-white/10">
      <div
        className="h-[55vh] w-full bg-cover bg-center sm:h-[60vh] lg:h-[70vh]"
        style={{ backgroundImage: bg }}
      />
      <div className="absolute inset-0 bg-gradient-to-t from-black via-black/60 to-black/10" />
      <div className="absolute inset-x-0 bottom-0 p-6 md:p-8">
        <div className="max-w-2xl space-y-3">
          <div className="inline-flex items-center gap-2 rounded-full bg-white/10 px-3 py-1 text-[11px] text-white/80 ring-1 ring-white/10">
            <span className="h-1.5 w-1.5 rounded-full bg-red-500" />
            Featured
          </div>
          <h1 className="text-2xl font-semibold leading-tight text-white md:text-4xl">
            {movie.title}
          </h1>
          <p className="line-clamp-3 text-sm leading-6 text-white/70 md:text-base">
            {movie.overview || "No overview available."}
          </p>
          <div className="flex flex-wrap items-center gap-3 pt-2">
            <Link
              href={`/watch/${movie.id}`}
              className="inline-flex items-center justify-center rounded-lg bg-white px-4 py-2 text-sm font-semibold text-black transition hover:bg-white/90"
            >
              ▶ Play
            </Link>
            <button
              type="button"
              onClick={onOpen}
              className="inline-flex items-center justify-center rounded-lg bg-white/10 px-4 py-2 text-sm font-semibold text-white ring-1 ring-white/15 transition hover:bg-white/15"
            >
              More Info
            </button>
            <div className="text-xs text-white/60">
              ★ {movie.rating?.toFixed(1) ?? "—"}
              {movie.runtime ? ` • ${movie.runtime} min` : ""}
              {movie.release_date ? ` • ${movie.release_date}` : ""}
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

