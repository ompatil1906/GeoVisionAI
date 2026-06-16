import Link from "next/link";
import { Activity, Satellite } from "lucide-react";

export function Header() {
  return (
    <header className="sticky top-0 z-40 border-b border-slate-200 bg-white/90 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3 sm:px-6 lg:px-8">
        <Link href="/" className="flex items-center gap-3 font-semibold text-slate-950">
          <span className="grid h-10 w-10 place-items-center rounded-lg bg-slate-950 text-white">
            <Satellite size={21} aria-hidden="true" />
          </span>
          <span>GeoVision AI</span>
        </Link>
        <Link
          href="/dashboard"
          className="inline-flex items-center gap-2 rounded-lg bg-slate-950 px-4 py-2 text-sm font-medium text-white transition hover:bg-slate-800"
        >
          <Activity size={17} aria-hidden="true" />
          Start Analysis
        </Link>
      </div>
    </header>
  );
}

