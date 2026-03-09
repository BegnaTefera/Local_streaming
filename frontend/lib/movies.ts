import { api } from "./api";
import type { Movie, PaginatedMovies } from "./types";

export async function getMovies(page = 1, limit = 24): Promise<PaginatedMovies> {
  const { data } = await api.get<PaginatedMovies>("/movies", {
    params: { page, limit },
  });
  return data;
}

export async function getTopRated(
  page = 1,
  limit = 24,
): Promise<PaginatedMovies> {
  const { data } = await api.get<PaginatedMovies>("/movies/top-rated", {
    params: { page, limit },
  });
  return data;
}

export async function getRecent(page = 1, limit = 24): Promise<PaginatedMovies> {
  const { data } = await api.get<PaginatedMovies>("/movies/recent", {
    params: { page, limit },
  });
  return data;
}

export async function getByGenre(
  genre: string,
  page = 1,
  limit = 24,
): Promise<PaginatedMovies> {
  const { data } = await api.get<PaginatedMovies>(`/movies/genre/${genre}`, {
    params: { page, limit },
  });
  return data;
}

export async function getMovieById(id: string): Promise<Movie> {
  const { data } = await api.get<Movie>(`/movies/${id}`);
  return data;
}

export const searchMovies = async (query: string, page = 1, limit = 20) => {
  const res = await api.get("/movies/search", {
    params: { q: query, page, limit },
  });

  return res.data;
};