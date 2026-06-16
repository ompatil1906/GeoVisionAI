"use client";

import { BarChart3, Download, Flame, Layers, Radar, Waves } from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import type { AnalysisResponse, AnalysisType } from "@/types/analysis";

type ResultPanelProps = {
  analysisType: AnalysisType;
  result: AnalysisResponse | null;
  onDownloadReport: () => void;
  reportLoading: boolean;
};

const iconByType = {
  "land-cover": Layers,
  flood: Waves,
  fire: Flame,
  change: Radar
};

export function ResultPanel({ analysisType, result, onDownloadReport, reportLoading }: ResultPanelProps) {
  const Icon = iconByType[analysisType];

  if (!result) {
    return (
      <section className="rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex items-center gap-3 text-slate-700">
          <BarChart3 size={22} aria-hidden="true" />
          <h2 className="text-lg font-semibold text-slate-950">Analysis Results</h2>
        </div>
        <p className="mt-4 text-sm leading-6 text-slate-600">
          Upload imagery and run an analysis to view class probabilities, affected-area metrics, masks, overlays, and a
          generated technical explanation.
        </p>
      </section>
    );
  }

  const cards = resultCards(result);
  const chartData = chartRows(result);

  return (
    <section className="rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <div className="grid h-10 w-10 place-items-center rounded-lg bg-slate-950 text-white">
            <Icon size={21} aria-hidden="true" />
          </div>
          <div>
            <h2 className="text-lg font-semibold text-slate-950">Analysis Results</h2>
            <p className="text-xs uppercase tracking-[0.18em] text-cyan-700">{analysisType.replace("-", " ")}</p>
          </div>
        </div>
        <button
          type="button"
          onClick={onDownloadReport}
          disabled={reportLoading}
          className="inline-flex items-center gap-2 rounded-lg bg-cyan-700 px-4 py-2 text-sm font-medium text-white transition hover:bg-cyan-800 disabled:cursor-not-allowed disabled:opacity-60"
        >
          <Download size={17} aria-hidden="true" />
          {reportLoading ? "Preparing" : "Report"}
        </button>
      </div>

      <div className="mt-6 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        {cards.map((card) => (
          <div key={card.label} className="rounded-lg border border-slate-200 bg-slate-50 p-4">
            <p className="text-xs font-medium uppercase tracking-[0.16em] text-slate-500">{card.label}</p>
            <p className="mt-2 text-2xl font-semibold text-slate-950">{card.value}</p>
          </div>
        ))}
      </div>

      {chartData.length > 0 ? (
        <div className="mt-6 h-64 rounded-lg border border-slate-200 p-3">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" tick={{ fontSize: 12 }} />
              <YAxis tick={{ fontSize: 12 }} />
              <Tooltip />
              <Bar dataKey="value" fill="#0369a1" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      ) : null}

      <p className="mt-6 text-sm leading-6 text-slate-700">{result.explanation}</p>
    </section>
  );
}

function resultCards(result: AnalysisResponse) {
  if ("predicted_class" in result) {
    return [
      { label: "Class", value: result.predicted_class },
      { label: "Confidence", value: `${Math.round(result.confidence_score * 100)}%` },
      { label: "Top Candidate", value: result.top_3[0]?.class_name ?? "N/A" },
      { label: "Analysis ID", value: result.analysis_id.slice(0, 8) }
    ];
  }
  if ("flooded_area_percentage" in result) {
    return [
      { label: "Flooded Area", value: `${result.flooded_area_percentage}%` },
      { label: "Risk", value: result.risk_level },
      { label: "Output", value: "Mask + Overlay" },
      { label: "Analysis ID", value: result.analysis_id.slice(0, 8) }
    ];
  }
  if ("burned_area_percentage" in result) {
    return [
      { label: "Burned Area", value: `${result.burned_area_percentage}%` },
      { label: "Severity", value: result.severity },
      { label: "Score", value: `${result.severity_score}/100` },
      { label: "Analysis ID", value: result.analysis_id.slice(0, 8) }
    ];
  }
  return [
    { label: "Changed Area", value: `${result.change_percentage}%` },
    { label: "Category", value: result.change_category },
    { label: "Output", value: "Heatmap + Overlay" },
    { label: "Analysis ID", value: result.analysis_id.slice(0, 8) }
  ];
}

function chartRows(result: AnalysisResponse) {
  if ("top_3" in result) {
    return result.top_3.map((row) => ({ name: row.class_name, value: Math.round(row.probability * 100) }));
  }
  if ("flooded_area_percentage" in result) {
    return [{ name: "Flooded", value: result.flooded_area_percentage }];
  }
  if ("burned_area_percentage" in result) {
    return [{ name: "Burned", value: result.burned_area_percentage }];
  }
  return [{ name: "Changed", value: result.change_percentage }];
}

