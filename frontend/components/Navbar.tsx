import Link from "next/link";
import SearchBar from "./SearchBar";

export function Navbar() {
  return (
    <header className="sticky top-0 z-40 border-b border-white/10 bg-black/70 backdrop-blur">
      <div className="mx-auto flex h-14 w-full max-w-[1200px] items-center justify-between px-3 sm:px-4 lg:max-w-[1400px]">
        <Link href="/" className="flex items-center gap-2">
          <div className="h-6 w-2 rounded bg-red-600" />
          <span className="text-sm font-semibold tracking-wide text-white">
            MYFLIX
          </span>
        </Link>
        <div className="flex items-center gap-4">
          <SearchBar />
        </div> 
      </div>
    </header>
  );
}

