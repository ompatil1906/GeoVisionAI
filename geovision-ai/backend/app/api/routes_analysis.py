from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.analysis import (
    ChangeDetectionResponse,
    FireDetectionResponse,
    FloodDetectionResponse,
    LandCoverResponse,
)
from app.services.change_detection_service import analyze_change
from app.services.fire_service import analyze_fire
from app.services.flood_service import analyze_flood
from app.services.land_cover_service import analyze_land_cover

router = APIRouter(prefix="/analyze", tags=["analysis"])


@router.post("/land-cover", response_model=LandCoverResponse)
def land_cover(file: UploadFile = File(...), db: Session = Depends(get_db)) -> dict:
    return analyze_land_cover(file=file, db=db)


@router.post("/flood", response_model=FloodDetectionResponse)
def flood(
    before_image: UploadFile = File(...),
    after_image: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> dict:
    return analyze_flood(before_image=before_image, after_image=after_image, db=db)


@router.post("/fire", response_model=FireDetectionResponse)
def fire(file: UploadFile = File(...), db: Session = Depends(get_db)) -> dict:
    return analyze_fire(file=file, db=db)


@router.post("/change", response_model=ChangeDetectionResponse)
def change(
    before_image: UploadFile = File(...),
    after_image: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> dict:
    return analyze_change(before_image=before_image, after_image=after_image, db=db)

