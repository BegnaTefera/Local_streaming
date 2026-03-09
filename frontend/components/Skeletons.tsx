export function HeroSkeleton() {
  return (
    <div className="relative h-[55vh] w-full overflow-hidden rounded-2xl bg-white/5 sm:h-[60vh] lg:h-[70vh]">
      <div className="absolute inset-0 animate-pulse bg-gradient-to-br from-white/5 via-white/10 to-white/5" />
    </div>
  );
}

export function RowSkeleton({ title }: { title: string }) {
  return (
    <section className="space-y-3">
      <div className="flex items-end justify-between px-1">
        <div className="h-5 w-40 animate-pulse rounded bg-white/10" />
        <div className="text-[11px] text-white/30">{title}</div>
      </div>
      <div className="flex gap-3 overflow-hidden">
        {Array.from({ length: 8 }).map((_, i) => (
          <div
            key={i}
            className="h-[210px] w-[140px] shrink-0 animate-pulse rounded-xl bg-white/10"
          />
        ))}
      </div>
    </section>
  );
}

