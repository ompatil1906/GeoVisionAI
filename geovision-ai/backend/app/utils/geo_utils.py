from pathlib import Path
from typing import Any


def extract_raster_metadata(path: Path) -> dict[str, Any]:
    """Return lightweight geospatial metadata when rasterio can read the file."""

    try:
        import rasterio
    except ImportError:
        return {"available": False, "reason": "rasterio is not installed"}

    try:
        with rasterio.open(path) as dataset:
            bounds = dataset.bounds
            return {
                "available": True,
                "driver": dataset.driver,
                "width": dataset.width,
                "height": dataset.height,
                "count": dataset.count,
                "crs": str(dataset.crs) if dataset.crs else None,
                "bounds": {
                    "left": bounds.left,
                    "bottom": bounds.bottom,
                    "right": bounds.right,
                    "top": bounds.top,
                },
            }
    except Exception as exc:
        return {"available": False, "reason": str(exc)}

