import axios from "axios";

import type { AnalysisResponse, AnalysisType, ReportResponse } from "@/types/analysis";

export const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

const client = axios.create({
  baseURL: API_BASE_URL
});

export async function runAnalysis(
  analysisType: AnalysisType,
  primaryFile: File,
  secondaryFile?: File | null
): Promise<AnalysisResponse> {
  const formData = new FormData();

  if (analysisType === "land-cover" || analysisType === "fire") {
    formData.append("file", primaryFile);
  } else {
    if (!secondaryFile) {
      throw new Error("Before and after images are required for this analysis.");
    }
    formData.append("before_image", primaryFile);
    formData.append("after_image", secondaryFile);
  }

  const response = await client.post(`/api/analyze/${analysisType}`, formData, {
    headers: { "Content-Type": "multipart/form-data" }
  });
  return response.data;
}

export async function generateReport(
  analysisType: AnalysisType,
  result: AnalysisResponse,
  visualOutputUrl?: string
): Promise<ReportResponse> {
  const response = await client.post("/api/reports/generate", {
    analysis_type: analysisType,
    result,
    input_image_url: "input_url" in result ? result.input_url : undefined,
    second_input_image_url: "before_url" in result ? result.before_url : undefined,
    visual_output_url: visualOutputUrl
  });
  return response.data;
}

