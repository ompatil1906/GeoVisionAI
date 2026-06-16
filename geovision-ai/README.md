# GeoVision AI: Satellite-Based Multi-Hazard Monitoring Platform

GeoVision AI is a full-stack satellite intelligence platform built for ISRO/NRSC, IIRS, SAC, and remote-sensing AI portfolio use. It lets users upload satellite imagery, run land-cover classification, flood detection, burned-area detection, and before/after change detection, then inspect geospatial overlays and export an AI-style PDF report.

The project is intentionally honest about ML maturity: trained production weights are not bundled. The backend includes a ResNet-ready land-cover inference wrapper, a EuroSAT training notebook, and classical computer-vision fallbacks so the system is runnable locally without downloading large datasets.

## Problem Statement

Remote-sensing teams often need fast, explainable screening tools for floods, fire scars, land-use patterns, and rapid landscape change. GeoVision AI demonstrates how a modern web platform can combine satellite image upload, geospatial visualization, ML-ready inference services, OpenCV baselines, database persistence, and PDF reporting into one deployable workflow.

## ISRO/NRSC Relevance

- Demonstrates applied satellite image analytics for disaster response and land-resource monitoring.
- Uses remote-sensing indices such as NDWI and NBR as production upgrade paths.
- Supports GeoTIFF-style raster inputs through `rasterio` where metadata is available.
- Presents outputs as masks, overlays, heatmaps, risk scores, and technical explanations.
- Uses a production-shaped stack: FastAPI, PostgreSQL/PostGIS-ready storage, Docker Compose, and a Next.js dashboard.

## Features

- Upload `.jpg`, `.png`, `.tif`, and `.tiff` satellite images.
- Land-cover classification for Forest, Water, Urban, Agriculture, Barren Land, Road, Residential, and Industrial classes.
- Flood detection using before/after image comparison and RGB water segmentation fallback.
- Burned-area detection using RGB burn-scar segmentation fallback with NBR/dNBR upgrade notes.
- Change detection using image alignment, absolute differencing, thresholding, morphology, heatmaps, and overlays.
- Interactive dashboard with Leaflet map overlay, charts, result cards, and report download.
- PDF report generation with imagery, summary metrics, visual output, explanation, and timestamp.
- SQLAlchemy analysis record persistence with PostgreSQL in Docker and SQLite fallback locally.

## Architecture

```text
Satellite Image Upload
        |
        v
Next.js Dashboard ---- Axios ---- FastAPI API
                                |
                                +-- Upload service -> backend/uploads
                                +-- Land-cover service -> ResNet wrapper or CV fallback
                                +-- Flood service -> water masks + before/after comparison
                                +-- Fire service -> burn mask + severity scoring
                                +-- Change service -> diff mask + heatmap
                                +-- Report service -> PDF via ReportLab
                                |
                                +-- SQLAlchemy -> PostgreSQL/PostGIS in Docker
                                |
                                v
                         backend/outputs
```

## Tech Stack

Backend: Python, FastAPI, Uvicorn, Pydantic, SQLAlchemy, PostgreSQL, optional PostGIS, Rasterio, GeoPandas, Shapely, OpenCV, NumPy, Pandas, Pillow, PyTorch, scikit-learn, Matplotlib, ReportLab.

Frontend: Next.js, React, TypeScript, Tailwind CSS, Leaflet, Recharts, Axios, Lucide icons.

DevOps: Docker, Docker Compose, GitHub Actions, `.env.example`.

## Folder Structure

```text
geovision-ai/
  backend/
    app/
      main.py
      config.py
      database.py
      models/
      schemas/
      api/
      services/
      ml/
      utils/
    uploads/
    outputs/
    requirements.txt
    Dockerfile
  frontend/
    app/
    components/
    lib/
    types/
    public/
    package.json
    Dockerfile
  notebooks/
    train_eurosat_land_cover.ipynb
  data/
    sample_images/
    sample_outputs/
  scripts/
    create_sample_assets.py
  docker-compose.yml
  README.md
  .env.example
```

## Local Setup

Use Python 3.11 for the backend. The Docker image uses Python 3.11, and the pinned PyTorch/Rasterio wheels are verified against that version.

Create demo sample images:

```bash
python scripts/create_sample_assets.py
```

Backend:

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Smoke-test the API against the bundled sample images:

```bash
backend/venv/bin/python scripts/smoke_test_api.py
```

Open:

- Frontend: `http://localhost:3000`
- Backend health: `http://localhost:8000/api/health`
- Swagger docs: `http://localhost:8000/docs`

## Docker Setup

From the project root:

```bash
docker-compose up --build
```

Services:

- Frontend: `http://localhost:3000`
- Backend: `http://localhost:8000`
- PostgreSQL/PostGIS: `localhost:5432`

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/api/health` | Backend health check |
| `POST` | `/api/upload` | Upload one satellite image |
| `POST` | `/api/analyze/land-cover` | Land-cover prediction from one image |
| `POST` | `/api/analyze/flood` | Flood detection from before/after images |
| `POST` | `/api/analyze/fire` | Burned-area detection from one image |
| `POST` | `/api/analyze/change` | Change detection from before/after images |
| `POST` | `/api/reports/generate` | Generate a PDF report from analysis results |

Example change-detection request:

```bash
curl -X POST http://localhost:8000/api/analyze/change \
  -F "before_image=@data/sample_images/before_scene.png" \
  -F "after_image=@data/sample_images/after_urban_change_scene.png"
```

## Dataset Information

Do not download massive datasets automatically. Use these sources manually and document the date, region, bands, and preprocessing choices in your experiments.

- EuroSAT: land-cover classification dataset based on Sentinel-2 patches. Use for training the ResNet/EfficientNet classifier.
- Sentinel-2 from Copernicus Browser: multispectral imagery for NDWI/MNDWI flood mapping, NDVI vegetation monitoring, and NBR/dNBR burned-area analysis.
- Landsat from USGS EarthExplorer: long-term historical scenes for change detection and burn severity studies.
- NASA FIRMS: active fire and thermal anomaly points for validating fire-event context.
- OpenStreetMap: optional road, settlement, and boundary layers for map overlays and interpretation.

## Model Training

Use `notebooks/train_eurosat_land_cover.ipynb` to fine-tune ResNet-18 on a EuroSAT-style image folder. After training, set:

```bash
LAND_COVER_WEIGHTS_PATH=./models/eurosat_resnet18.pt
```

The current runtime fallback uses color, vegetation, water, texture, and edge-density cues. It is appropriate for demo behavior, not for scientific accuracy claims.

## Screenshots

Add screenshots after running the dashboard:

- Home page hero
- Dashboard upload panel
- Flood overlay and mask
- Change heatmap
- Generated PDF report

## Future Scope

- Add Sentinel-2 band-stack ingestion and true NDWI/MNDWI/NBR/dNBR workflows.
- Add cloud and shadow masking.
- Add U-Net or DeepLabV3 segmentation models for flood and burned-area masks.
- Add Grad-CAM or saliency maps for land-cover explainability.
- Add georeferenced raster output and vectorized polygons for GIS export.
- Add authentication, project workspaces, and long-running batch jobs.
- Add STAC catalog integration for searching public satellite scenes.

## Resume Bullet

Built GeoVision AI, an end-to-end satellite intelligence platform using FastAPI, React, PyTorch, OpenCV, and geospatial analysis to perform land-cover classification, flood detection, burned-area detection, and change detection from satellite imagery.

## Interview Talking Points

- Explain why the MVP uses classical CV fallbacks and how you would replace them with trained models.
- Discuss NDWI for flood mapping and NBR/dNBR for burn severity using Sentinel-2 or Landsat bands.
- Walk through backend modularity: routes call services, services call ML/image utilities, outputs are persisted and served statically.
- Describe how Docker Compose moves local SQLite development to PostgreSQL/PostGIS-ready deployment.
- Be clear that portfolio demo images are synthetic and that scientific validation requires labeled datasets and field-calibrated thresholds.
