import Link from "next/link";
import { ArrowRight, Flame, Layers3, Radar, Satellite, Waves } from "lucide-react";

import { FeatureCard } from "@/components/FeatureCard";
import { Header } from "@/components/Header";

const features = [
  {
    title: "Land Cover Classification",
    body: "Classifies uploaded satellite scenes into terrain and built-environment classes with a ResNet-ready inference wrapper.",
    icon: Layers3
  },
  {
    title: "Flood Detection",
    body: "Compares before and after scenes to estimate new water extent, risk level, and a flood overlay.",
    icon: Waves
  },
  {
    title: "Burned Area Detection",
    body: "Detects likely burn scars with NBR-ready processing and RGB fallback segmentation for demos.",
    icon: Flame
  },
  {
    title: "Change Detection",
    body: "Highlights changed pixels across time using image alignment, differencing, heatmaps, and morphology.",
    icon: Radar
  }
];

export default function HomePage() {
  return (
    <>
      <Header />
      <main>
        <section className="hero-visual min-h-[calc(100vh-66px)] text-white">
          <div className="mx-auto flex min-h-[calc(100vh-66px)] max-w-7xl items-center px-4 py-16 sm:px-6 lg:px-8">
            <div className="max-w-3xl">
              <div className="mb-5 inline-flex items-center gap-2 rounded-lg border border-white/20 bg-white/10 px-3 py-2 text-sm backdrop-blur">
                <Satellite size={17} aria-hidden="true" />
                ISRO/NRSC-style internship portfolio project
              </div>
              <h1 className="text-4xl font-semibold leading-tight sm:text-5xl lg:text-6xl">
                GeoVision AI: Satellite-Based Multi-Hazard Monitoring Platform
              </h1>
              <p className="mt-6 max-w-2xl text-base leading-7 text-slate-100 sm:text-lg">
                A production-shaped FastAPI and Next.js platform for satellite imagery upload, land-cover inference,
                flood mapping, burn-scar estimation, change detection, geospatial overlays, and PDF reporting.
              </p>
              <Link
                href="/dashboard"
                className="mt-8 inline-flex items-center gap-2 rounded-lg bg-cyan-500 px-5 py-3 text-sm font-semibold text-slate-950 transition hover:bg-cyan-400"
              >
                Start Analysis
                <ArrowRight size={18} aria-hidden="true" />
              </Link>
            </div>
          </div>
        </section>

        <section className="bg-slate-50 py-14">
          <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
            <div className="mb-8 max-w-3xl">
              <p className="text-sm font-semibold uppercase tracking-[0.18em] text-cyan-700">Remote sensing AI</p>
              <h2 className="mt-2 text-3xl font-semibold text-slate-950">Analysis modules for operational demos</h2>
            </div>
            <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
              {features.map((feature) => (
                <FeatureCard key={feature.title} {...feature} />
              ))}
            </div>
          </div>
        </section>
      </main>
    </>
  );
}

