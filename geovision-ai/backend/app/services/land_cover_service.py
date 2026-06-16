from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.config import get_settings
from app.ml.land_cover_model import LandCoverPredictor
from app.services.image_service import load_rgb_image
from app.services.record_service import create_analysis_record
from app.utils.file_utils import save_upload_file


def analyze_land_cover(file: UploadFile, db: Session) -> dict:
    stored = save_upload_file(file)
    image = load_rgb_image(stored.path)
    predictor = LandCoverPredictor(get_settings().land_cover_weights_path)
    prediction = predictor.predict(image)

    record = create_analysis_record(
        db=db,
        analysis_type="land-cover",
        input_file=stored.url,
        result_json=prediction,
        output_files={},
    )
    return {"analysis_id": record.id, "input_url": stored.url, **prediction}

