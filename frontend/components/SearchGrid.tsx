import { Movie } from "@/lib/types"
import Image from "next/image";
import { absoluteApiUrl } from "../lib/api";


export function Props({
  movie,
  onClick,
}: {
  movie: Movie;
  onClick: (movie: Movie) => void;
}) {
  const poster =
    movie.poster_url ? absoluteApiUrl(movie.poster_url) : "/placeholder-poster.svg";

  return (
    <div
      className="cursor-pointer transform hover:scale-105 transition"
      onClick={() => onClick(movie)}
    >
      <Image
        src={poster}
        alt={movie.title}
        fill
        sizes="140px"
        className="rounded-lg object-cover"
        loading="eager"
        unoptimized
      />

      <h3 className="mt-2 text-sm">{movie.title}</h3>
    </div>
  )
}