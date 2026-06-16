"use client";

import Image from "next/image";
import { useMemo, useState } from "react";
import { AlertCircle, Flame, Layers3, Loader2, Play, Radar, Waves } from "lucide-react";
import type { LucideIcon } from "lucide-react";

import { FileDropzone } from "@/components/FileDropzone";
import { Header } from "@/components/Header";
import { MapPanel } from "@/components/MapPanel";
import { ResultPanel } from "@/components/ResultPanel";
import { API_BASE_URL, generateReport, runAnalysis } from "@/lib/api";
import type { AnalysisResponse, AnalysisType } from "@/types/analysis";

const analysisOptions: Array<{ type: AnalysisType; label: string; icon: LucideIcon }> = [
  { type: "land-cover", label: "Land Cover", icon: Layers3 },
  { type: "flood", label: "Flood", icon: Waves },
  { type: "fire", label: "Fire", icon: Flame },
  { type: "change", label: "Change", icon: Radar }
];

export default function DashboardPage() {
  const [analysisType, setAnalysisType] = useState<AnalysisType>("change");
  const [primaryFile, setPrimaryFile] = useState<File | null>(null);
  const [secondaryFile, setSecondaryFile] = useState<File | null>(null);
  const [result, setResult] = useState<AnalysisResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [reportLoading, setReportLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const needsPair = analysisType === "flood" || analysisType === "change";
  const outputUrl = useMemo(() => {
    if (!result) {
      return undefined;
    }
    if ("overlay_image_url" in result) {
      return result.overlay_image_url;
    }
    return undefined;
  }, [result]);
  const maskUrl = useMemo(() => {
    if (!result) {
      return undefined;
    }
    if ("mask_image_url" in result) {
      return result.mask_image_url;
    }
    if ("heatmap_image_url" in result) {
      return result.heatmap_image_url;
    }
    return undefined;
  }, [result]);
  const mapImageUrl = useMemo(() => {
    if (!result) {
      return undefined;
    }
    return outputUrl ?? result.input_url;
  }, [outputUrl, result]);

  async function handleRun() {
    setError(null);
    setResult(null);
    if (!primaryFile || (needsPair && !secondaryFile)) {
      setError(needsPair ? "Select both before and after images." : "Select an image to analyze.");
      return;
    }

    setLoading(true);
    try {
      const response = await runAnalysis(analysisType, primaryFile, secondaryFile);
      setResult(response);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Analysis failed.");
    } finally {
      setLoading(false);
    }
  }

  async function handleReport() {
    if (!result) {
      return;
    }
    setReportLoading(true);
    setError(null);
    try {
      const report = await generateReport(analysisType, result, outputUrl ?? maskUrl);
      window.open(`${API_BASE_URL}${report.report_url}`, "_blank", "noopener,noreferrer");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Report generation failed.");
    } finally {
      setReportLoading(false);
    }
  }

  return (
    <>
      <Header />
      <main className="min-h-screen bg-slate-50">
        <section className="border-b border-slate-200 bg-white">
          <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
            <p className="text-sm font-semibold uppercase tracking-[0.18em] text-cyan-700">Mission dashboard</p>
            <h1 className="mt-2 text-3xl font-semibold text-slate-950">Satellite intelligence workspace</h1>
            <p className="mt-3 max-w-3xl text-sm leading-6 text-slate-600">
              Upload satellite imagery, select an analysis module, inspect output masks and overlays, then export a PDF
              report for portfolio or project review.
            </p>
          </div>
        </section>

        <section className="mx-auto grid max-w-7xl gap-6 px-4 py-6 sm:px-6 lg:grid-cols-[380px_minmax(0,1fr)] lg:px-8">
          <aside className="space-y-5">
            <div className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
              <h2 className="text-lg font-semibold text-slate-950">Analysis Type</h2>
              <div className="mt-4 grid grid-cols-2 gap-2">
                {analysisOptions.map((option) => {
                  const Icon = option.icon;
                  const active = analysisType === option.type;
                  return (
                    <button
                      key={option.type}
                      type="button"
                      onClick={() => {
                        setAnalysisType(option.type);
                        setResult(null);
                        setError(null);
                      }}
                      className={`inline-flex items-center justify-center gap-2 rounded-lg border px-3 py-3 text-sm font-medium transition ${
                        active
                          ? "border-cyan-700 bg-cyan-700 text-white"
                          : "border-slate-200 bg-white text-slate-700 hover:border-cyan-500"
                      }`}
                    >
                      <Icon size={17} aria-hidden="true" />
                      {option.label}
                    </button>
                  );
                })}
              </div>
            </div>

            <div className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
              <h2 className="text-lg font-semibold text-slate-950">Upload Imagery</h2>
              <div className="mt-4 space-y-3">
                <FileDropzone
                  label={needsPair ? "Before image" : "Satellite image"}
                  file={primaryFile}
                  onChange={setPrimaryFile}
                />
                {needsPair ? (
                  <FileDropzone label="After image" file={secondaryFile} onChange={setSecondaryFile} />
                ) : null}
              </div>
              <button
                type="button"
                onClick={handleRun}
                disabled={loading}
                className="mt-5 inline-flex w-full items-center justify-center gap-2 rounded-lg bg-slate-950 px-4 py-3 text-sm font-semibold text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-60"
              >
                {loading ? <Loader2 size={18} className="animate-spin" aria-hidden="true" /> : <Play size={18} aria-hidden="true" />}
                {loading ? "Running Analysis" : "Run Analysis"}
              </button>
            </div>

            {error ? (
              <div className="flex gap-3 rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-800">
                <AlertCircle size={18} aria-hidden="true" />
                <p>{error}</p>
              </div>
            ) : null}
          </aside>

          <div className="space-y-6">
            <ResultPanel
              analysisType={analysisType}
              result={result}
              onDownloadReport={handleReport}
              reportLoading={reportLoading}
            />

            <div className="grid gap-6 xl:grid-cols-2">
              <MapPanel
                imageUrl={mapImageUrl}
                maskUrl={maskUrl}
                apiBaseUrl={API_BASE_URL}
              />
              <VisualPanel result={result} />
            </div>
          </div>
        </section>
      </main>
    </>
  );
}

function VisualPanel({ result }: { result: AnalysisResponse | null }) {
  if (!result) {
    return (
      <section className="rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
        <h2 className="text-lg font-semibold text-slate-950">Visual Output</h2>
        <div className="mt-3 grid min-h-[360px] place-items-center rounded-lg border border-slate-200 bg-slate-100 text-sm text-slate-500">
          Awaiting analysis output
        </div>
      </section>
    );
  }

  const overlay = "overlay_image_url" in result ? result.overlay_image_url : undefined;
  const mask = "mask_image_url" in result ? result.mask_image_url : "heatmap_image_url" in result ? result.heatmap_image_url : undefined;

  return (
    <section className="rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
      <h2 className="text-lg font-semibold text-slate-950">Visual Output</h2>
      <div className="mt-3 grid gap-3">
        {overlay ? (
          <figure className="overflow-hidden rounded-lg border border-slate-200 bg-slate-100">
            <Image
              src={`${API_BASE_URL}${overlay}`}
              alt="Analysis overlay"
              width={900}
              height={520}
              unoptimized
              className="h-64 w-full object-cover"
            />
            <figcaption className="px-3 py-2 text-xs font-medium text-slate-600">Overlay</figcaption>
          </figure>
        ) : (
          <figure className="overflow-hidden rounded-lg border border-slate-200 bg-slate-100">
            <Image
              src={`${API_BASE_URL}${result.input_url}`}
              alt="Uploaded image"
              width={900}
              height={520}
              unoptimized
              className="h-64 w-full object-cover"
            />
            <figcaption className="px-3 py-2 text-xs font-medium text-slate-600">Input image</figcaption>
          </figure>
        )}
        {mask ? (
          <figure className="overflow-hidden rounded-lg border border-slate-200 bg-slate-100">
            <Image
              src={`${API_BASE_URL}${mask}`}
              alt="Analysis mask or heatmap"
              width={900}
              height={520}
              unoptimized
              className="h-64 w-full object-cover"
            />
            <figcaption className="px-3 py-2 text-xs font-medium text-slate-600">Mask / Heatmap</figcaption>
          </figure>
        ) : null}
      </div>
    </section>
  );
}
