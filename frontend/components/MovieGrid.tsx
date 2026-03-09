import {MovieCard} from "./MovieCard";
import {Movie} from "../lib/types";



export default function MovieGrid({ 
    movies,
    onClick
}: { 
    movies: Movie[]; 
    onClick: (movie: Movie) => void }) {
  return (
    <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-6">
      {movies.map((movie: Movie) => (

        <MovieCard key={movie.id} movie={movie} onClick={onClick} />
      ))}
    </div>
  );
}