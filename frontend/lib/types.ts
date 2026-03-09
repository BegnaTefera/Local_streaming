export type Movie = {
  id: string;
  title: string;
  original_title?: string | null;
  overview?: string | null;
  rating?: number | null;
  release_date?: string | null;
  genres: string[];
  runtime?: number | null;
  poster_path?: string | null;
  backdrop_path?: string | null;
  poster_url?: string | null;
  backdrop_url?: string | null;
  file_name?: string | null;
  file_path: string;
  file_size_mb?: number | null;
  tmdb_id?: number | null;
  stream_url: string;
};

export type PaginatedMovies = {
  items: Movie[];
  page: number;
  limit: number;
  total: number;
  pages: number;
};
