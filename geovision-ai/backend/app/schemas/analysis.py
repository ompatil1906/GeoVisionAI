from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = "ok"
    service: str = "GeoVision AI Backend"


class UploadResponse(BaseModel):
    file_id: str
    filename: str
    url: str


class TopProbability(BaseModel):
    class_name: str
    probability: float = Field(ge=0, le=1)


class LandCoverResponse(BaseModel):
    analysis_id: str
    predicted_class: str
    confidence_score: float = Field(ge=0, le=1)
    top_3: list[TopProbability]
    explanation: str
    input_url: str


class FloodDetectionResponse(BaseModel):
    analysis_id: str
    flooded_area_percentage: float
    mask_image_url: str
    overlay_image_url: str
    risk_level: str
    explanation: str
    input_url: str
    before_url: str


class FireDetectionResponse(BaseModel):
    analysis_id: str
    burned_area_percentage: float
    severity: str
    severity_score: float
    mask_image_url: str
    overlay_image_url: str
    explanation: str
    input_url: str


class ChangeDetectionResponse(BaseModel):
    analysis_id: str
    change_percentage: float
    change_category: str
    heatmap_image_url: str
    overlay_image_url: str
    explanation: str
    input_url: str
    before_url: str


class ReportRequest(BaseModel):
    analysis_type: str
    result: dict[str, Any]
    input_image_url: str | None = None
    second_input_image_url: str | None = None
    visual_output_url: str | None = None
    title: str = "GeoVision AI Satellite Analysis Report"


class ReportResponse(BaseModel):
    report_id: str
    report_url: str
    generated_at: datetime

