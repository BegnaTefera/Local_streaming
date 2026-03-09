"use client";

import { useEffect, useState } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import { searchMovies } from "@/lib/movies";
import MovieGrid from "@/components/MovieGrid";
import { Movie } from "@/lib/types"

export default function SearchPage() {
  const params = useSearchParams();
  const q = params.get("q") || "";
  const router = useRouter();
  const [movies, setMovies] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetch = async () => {
      if (!q) return;

      setLoading(true);

      const data = await searchMovies(q);

      setMovies(data.items);
      setLoading(false);
    };

    fetch();
  }, [q]);

  if (loading) return <div className="p-10">Loading...</div>;

  if (!movies.length)
    return <div className="p-10 text-gray-400">No results found</div>;

  const handleClick = (movie: Movie) => {
    router.push(`/watch/${movie.id}`)
  }


  return (
    <div className="p-10">
      <h1 className="text-2xl mb-6">Results for {q}</h1>
      <MovieGrid movies={movies} onClick = {handleClick}/>
    </div>
  );
}