export type AnalysisType = "land-cover" | "flood" | "fire" | "change";

export type TopProbability = {
  class_name: string;
  probability: number;
};

export type LandCoverResponse = {
  analysis_id: string;
  predicted_class: string;
  confidence_score: number;
  top_3: TopProbability[];
  explanation: string;
  input_url: string;
};

export type FloodResponse = {
  analysis_id: string;
  flooded_area_percentage: number;
  mask_image_url: string;
  overlay_image_url: string;
  risk_level: "Low" | "Medium" | "High";
  explanation: string;
  input_url: string;
  before_url: string;
};

export type FireResponse = {
  analysis_id: string;
  burned_area_percentage: number;
  severity: "Low" | "Medium" | "High";
  severity_score: number;
  mask_image_url: string;
  overlay_image_url: string;
  explanation: string;
  input_url: string;
};

export type ChangeResponse = {
  analysis_id: string;
  change_percentage: number;
  change_category: "Minor" | "Moderate" | "Severe";
  heatmap_image_url: string;
  overlay_image_url: string;
  explanation: string;
  input_url: string;
  before_url: string;
};

export type AnalysisResponse = LandCoverResponse | FloodResponse | FireResponse | ChangeResponse;

export type ReportResponse = {
  report_id: string;
  report_url: string;
  generated_at: string;
};

