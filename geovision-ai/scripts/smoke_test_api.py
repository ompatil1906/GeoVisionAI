from __future__ import annotations

import sys
from contextlib import ExitStack
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient


ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT / "backend"
SAMPLE_DIR = ROOT / "data" / "sample_images"
sys.path.insert(0, str(BACKEND_DIR))

from app.main import app  # noqa: E402


def upload_tuple(stack: ExitStack, path: Path) -> tuple[str, Any, str]:
    return (path.name, stack.enter_context(path.open("rb")), "image/png")


def main() -> None:
    before = SAMPLE_DIR / "before_scene.png"
    flood_after = SAMPLE_DIR / "after_flood_scene.png"
    fire = SAMPLE_DIR / "burned_area_scene.png"
    change_after = SAMPLE_DIR / "after_urban_change_scene.png"
    land = SAMPLE_DIR / "land_cover_scene.png"

    with TestClient(app) as client:
        health = client.get("/api/health")
        health.raise_for_status()

        with ExitStack() as stack:
            land_response = client.post(
                "/api/analyze/land-cover",
                files={"file": upload_tuple(stack, land)},
            )
        land_response.raise_for_status()

        with ExitStack() as stack:
            flood_response = client.post(
                "/api/analyze/flood",
                files={
                    "before_image": upload_tuple(stack, before),
                    "after_image": upload_tuple(stack, flood_after),
                },
            )
        flood_response.raise_for_status()

        with ExitStack() as stack:
            fire_response = client.post(
                "/api/analyze/fire",
                files={"file": upload_tuple(stack, fire)},
            )
        fire_response.raise_for_status()

        with ExitStack() as stack:
            change_response = client.post(
                "/api/analyze/change",
                files={
                    "before_image": upload_tuple(stack, before),
                    "after_image": upload_tuple(stack, change_after),
                },
            )
        change_response.raise_for_status()
        change_json = change_response.json()

        report_response = client.post(
            "/api/reports/generate",
            json={
                "analysis_type": "change",
                "result": change_json,
                "input_image_url": change_json["input_url"],
                "second_input_image_url": change_json["before_url"],
                "visual_output_url": change_json["overlay_image_url"],
            },
        )
        report_response.raise_for_status()

        print("health:", health.json())
        print("land_cover:", land_response.json()["predicted_class"])
        print("flood_risk:", flood_response.json()["risk_level"])
        print("fire_severity:", fire_response.json()["severity"])
        print("change_category:", change_json["change_category"])
        print("report:", report_response.json()["report_url"])


if __name__ == "__main__":
    main()
