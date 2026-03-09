"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useMemo, useRef, useState } from "react";

import { API_BASE_URL, absoluteApiUrl } from "../../../lib/api";
import { getMovieById } from "../../../lib/movies";
import type { Movie } from "../../../lib/types";

export default function WatchPage() {
  const params = useParams<{ id: string }>();
  const id = params?.id;

  const [movie, setMovie] = useState<Movie | null>(null);
  const [error, setError] = useState<string | null>(null);

  const videoRef = useRef<HTMLVideoElement | null>(null);
  const lastSavedRef = useRef<number>(0);

  const streamSrc = useMemo(() => {
    if (!id) return "";
    return `${API_BASE_URL}/stream/${id}`;
  }, [id]);

  useEffect(() => {
    let mounted = true;
    async function load() {
      if (!id) return;
      setError(null);
      try {
        const m = await getMovieById(id);
        if (!mounted) return;
        setMovie(m);
      } catch {
        if (!mounted) return;
        setError("Movie not found or backend unavailable.");
      }
    }
    void load();
    return () => {
      mounted = false;
    };
  }, [id]);

  useEffect(() => {
    const v = videoRef.current;
    if (!v || !id) return;

    const key = `watch:${id}:t`;

    const onLoadedMetadata = () => {
      try {
        const raw = localStorage.getItem(key);
        const t = raw ? Number(raw) : 0;
        if (Number.isFinite(t) && t > 0 && t < v.duration) {
          v.currentTime = t;
        }
      } catch {
        // ignore
      }
    };

    const onTimeUpdate = () => {
      const now = Date.now();
      if (now - lastSavedRef.current < 1000) return;
      lastSavedRef.current = now;
      try {
        localStorage.setItem(key, String(v.currentTime));
      } catch {
        // ignore
      }
    };

    v.addEventListener("loadedmetadata", onLoadedMetadata);
    v.addEventListener("timeupdate", onTimeUpdate);

    return () => {
      v.removeEventListener("loadedmetadata", onLoadedMetadata);
      v.removeEventListener("timeupdate", onTimeUpdate);
    };
  }, [id]);

  const backdrop = movie?.backdrop_url
    ? absoluteApiUrl(movie.backdrop_url)
    : null;

  return (
    <div className="min-h-screen bg-black">
      <div className="mx-auto w-full max-w-[1200px] px-3 py-4 sm:max-w-[1400px] sm:px-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <Link
            href="/"
            className="inline-flex items-center gap-2 rounded-lg bg-white/10 px-3 py-2 text-sm font-semibold text-white ring-1 ring-white/15 hover:bg-white/15"
          >
            ← Back
          </Link>
          <div className="text-sm font-semibold text-white/90">
            {movie?.title ?? "Watching"}
          </div>
          <div className="text-xs text-white/60">Local stream</div>
        </div>
      </div>

      <div className="mx-auto w-full max-w-[1200px] px-3 pb-10 sm:max-w-[1400px] sm:px-4">
        {error ? (
          <div className="rounded-2xl bg-red-500/10 p-4 text-sm text-red-200 ring-1 ring-red-500/20">
            {error}
          </div>
        ) : null}

        <div className="relative overflow-hidden rounded-2xl bg-black ring-1 ring-white/10">
          {backdrop ? (
            <div
              className="pointer-events-none absolute inset-0 opacity-20"
              style={{
                backgroundImage: `url(${backdrop})`,
                backgroundSize: "cover",
                backgroundPosition: "center",
              }}
            />
          ) : null}

          <div className="relative">
            <video
              ref={videoRef}
              className="aspect-video w-full bg-black"
              src={streamSrc}
              controls
              playsInline
              preload="metadata"
            />
          </div>
        </div>

        <div className="mt-5 text-xs text-white/50">
          Resume is saved locally in your browser (localStorage only).
        </div>
      </div>
    </div>
  );
}

