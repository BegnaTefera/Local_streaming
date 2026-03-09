"use client";

import type { Movie } from "../lib/types";
import { MovieCard } from "./MovieCard";

export function MovieRow({
  title,
  movies,
  onSelect,
}: {
  title: string;
  movies: Movie[];
  onSelect: (m: Movie) => void;
}) {
  if (!movies.length) return null;

  return (
    <section className="space-y-3">
      <div className="flex items-end justify-between px-1">
        <h2 className="text-sm font-semibold tracking-wide text-white/90">
          {title}
        </h2>
      </div>
      <div className="hide-scrollbar flex snap-x snap-mandatory gap-3 overflow-x-auto px-1 pb-2">
        {movies.map((m) => (
          <MovieCard key={m.id} movie={m} onClick={onSelect} />
        ))}
      </div>
    </section>
  );
}

