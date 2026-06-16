from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api import routes_analysis, routes_reports, routes_upload
from app.config import get_settings
from app.database import init_db
from app.schemas.analysis import HealthResponse
from app.utils.file_utils import ensure_storage_dirs

settings = get_settings()

app = FastAPI(
    title="GeoVision AI API",
    description="Satellite-based multi-hazard monitoring platform with land-cover, flood, fire, and change analysis.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup() -> None:
    ensure_storage_dirs()
    init_db()


app.mount("/uploads", StaticFiles(directory=str(settings.uploads_path)), name="uploads")
app.mount("/outputs", StaticFiles(directory=str(settings.outputs_path)), name="outputs")

app.include_router(routes_upload.router, prefix=settings.api_prefix)
app.include_router(routes_analysis.router, prefix=settings.api_prefix)
app.include_router(routes_reports.router, prefix=settings.api_prefix)


@app.get("/api/health", response_model=HealthResponse, tags=["health"])
def health() -> HealthResponse:
    return HealthResponse()

