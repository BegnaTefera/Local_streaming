"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

export default function SearchBar() {
  const router = useRouter();
  const [query, setQuery] = useState("");

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();

    if (!query.trim()) return;

    router.push(`/search?q=${encodeURIComponent(query)}`);
  };

  return (
    <form onSubmit={handleSearch} className="relative flex items-center">
  {/* Magnifying Glass Icon */}
  <div className="absolute left-3 text-gray-400 pointer-events-none">
    <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
    </svg>
  </div>

  <input
    type="text"
    placeholder="Titles, people, genres"
    className="bg-black/80 border border-transparent text-white text-sm px-10 py-1.5 w-64 focus:outline-none transition-all duration-300 placeholder:text-gray-400 rounded-full focus:ring-2 focus:ring-white/30 focus:ring-offset-2 focus:ring-offset-black/80"
    value={query}
    onChange={(e) => setQuery(e.target.value)}
  />
</form>
);
}