"use client";
import Image from "next/image";

import { absoluteApiUrl } from "../lib/api";
import type { Movie } from "../lib/types";

export function MovieCard({
  movie,
  onClick,
}: {
  movie: Movie;
  onClick: (movie: Movie) => void;
}) {
  const poster =
    movie.poster_url ? absoluteApiUrl(movie.poster_url) : "/placeholder-poster.svg";

  return (
    <button
      type="button"
      onClick={() => onClick(movie)}
      className="group relative w-[140px] shrink-0 snap-start text-left"
    >
      <div className="relative h-[210px] w-[140px] overflow-hidden rounded-xl bg-white/5 ring-1 ring-white/10 transition duration-200 group-hover:scale-[1.03] group-hover:ring-white/20">
        <Image
          src={poster}
          alt={movie.title}
          fill
          sizes="140px"
          className="object-cover"
          loading="lazy"
          unoptimized
        />
        <div className="absolute inset-0 bg-gradient-to-t from-black/70 via-black/0 to-black/0 opacity-0 transition group-hover:opacity-100" />
        <div className="absolute bottom-2 left-2 right-2 flex items-center justify-between opacity-0 transition group-hover:opacity-100">
          <div className="flex h-8 w-8 items-center justify-center rounded-full bg-white/90 text-black shadow">
            ▶
          </div>
          <div className="rounded bg-black/60 px-2 py-1 text-[11px] text-white/90">
            ★ {movie.rating?.toFixed(1) ?? "—"}
          </div>
        </div>
      </div>
      <div className="mt-2 space-y-0.5">
        <div className="line-clamp-1 text-xs font-medium text-white/90">
          {movie.title}
        </div>
        <div className="text-[11px] text-white/60">
          ★ {movie.rating?.toFixed(1) ?? "—"}
        </div>
      </div>
    </button>
  );
}

