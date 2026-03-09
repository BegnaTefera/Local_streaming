"use client";

import { useEffect, useMemo, useState } from "react";

import { Hero } from "../components/Hero";
import { MovieModal } from "../components/MovieModal";
import { MovieRow } from "../components/MovieRow";
import { Navbar } from "../components/Navbar";
import { HeroSkeleton, RowSkeleton } from "../components/Skeletons";
import { getByGenre, getMovieById, getRecent, getTopRated } from "../lib/movies";
import type { Movie } from "../lib/types";

type RowKey = "topRated" | "recent" | "romance" | "action" | "drama" | "comedy";

export default function HomePage() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [rows, setRows] = useState<Record<RowKey, Movie[]>>({
    topRated: [],
    recent: [],
    romance: [],
    action: [],
    drama: [],
    comedy: [],
  });

  const heroMovie = useMemo(() => {
    const candidates = [...rows.recent, ...rows.topRated].filter(Boolean);
    if (!candidates.length) return null;
    return candidates[Math.floor(Math.random() * candidates.length)];
  }, [rows.recent, rows.topRated]);

  const [modalOpen, setModalOpen] = useState(false);
  const [selected, setSelected] = useState<Movie | null>(null);

  useEffect(() => {
    let mounted = true;

    async function load() {
      setLoading(true);
      setError(null);
      try {
        const [top, recent, romance, action, drama, comedy] = await Promise.all([
          getTopRated(1, 24),
          getRecent(1, 24),
          getByGenre("Romance", 1, 24),
          getByGenre("Comedy", 1, 24),
          getByGenre("Action", 1, 24),
          getByGenre("Drama", 1, 24)
        ]);
        if (!mounted) return;
        setRows({
          topRated: top.items,
          recent: recent.items,
          romance: romance.items,
          action: action.items,
          drama: drama.items,
          comedy: comedy.items,
        });
      } catch {
        if (!mounted) return;
        setError(
          "Could not reach the backend API. Make sure FastAPI is running and NEXT_PUBLIC_API_BASE_URL is set.",
        );
      } finally {
        if (!mounted) return;
        setLoading(false);
      }
    }

    void load();
    return () => {
      mounted = false;
    };
  }, []);

  async function openMovie(m: Movie) {
    setSelected(m);
    setModalOpen(true);
    try {
      const full = await getMovieById(m.id);
      setSelected(full);
    } catch {
      // keep best-effort details
    }
  }

  return (
    <div className="min-h-screen bg-black">
      <Navbar />

      <main className="mx-auto w-full max-w-[1200px] space-y-10 px-3 pb-16 pt-4 sm:max-w-[1400px] sm:px-4 sm:pt-6">
        {loading ? (
          <HeroSkeleton />
        ) : heroMovie ? (
          <Hero movie={heroMovie} onOpen={() => openMovie(heroMovie)} />
        ) : (
          <div className="rounded-2xl bg-white/5 p-8 ring-1 ring-white/10">
            <div className="text-sm font-semibold text-white">
              No movies found
            </div>
            <div className="mt-1 text-sm text-white/60">
              Check your MongoDB `movies` collection and your media directory
              settings.
            </div>
          </div>
        )}

        {error ? (
          <div className="rounded-2xl bg-red-500/10 p-4 text-sm text-red-200 ring-1 ring-red-500/20">
            {error}
          </div>
        ) : null}

        {loading ? (
          <>
            <RowSkeleton title="Top Rated" />
            <RowSkeleton title="Recently Added" />
            <RowSkeleton title="Action" />
          </>
        ) : (
          <div className="space-y-10">
            <MovieRow
              title="Top Rated"
              movies={rows.topRated}
              onSelect={openMovie}
            />
            <MovieRow
              title="Recently Added"
              movies={rows.recent}
              onSelect={openMovie}
            />
            <MovieRow
              title="Romance"
              movies={rows.romance}
              onSelect={openMovie}
            />
            <MovieRow
              title="Action"
              movies={rows.action}
              onSelect={openMovie}
            />
            <MovieRow
              title="Drama"
              movies={rows.drama}
              onSelect={openMovie}
            />
            <MovieRow
              title="Comedy"
              movies={rows.comedy}
              onSelect={openMovie}
            />
          </div>
        )}
      </main>

      <MovieModal
        movie={selected}
        open={modalOpen}
        onClose={() => setModalOpen(false)}
      />
    </div>
  );
}
