from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.ml.indices import rgb_burn_mask
from app.ml.segmentation_utils import clean_binary_mask, mask_percentage, risk_from_percentage
from app.services.image_service import load_rgb_image
from app.services.record_service import create_analysis_record
from app.utils.file_utils import make_output_path, public_output_url, save_upload_file
from app.utils.visualization import overlay_mask, save_mask, save_rgb_image


def analyze_fire(file: UploadFile, db: Session) -> dict:
    stored = save_upload_file(file)
    image = load_rgb_image(stored.path)
    burned_mask = clean_binary_mask(rgb_burn_mask(image), kernel_size=5)
    burned_percentage = mask_percentage(burned_mask)
    severity = risk_from_percentage(burned_percentage, medium=8.0, high=20.0)
    severity_score = round(min(100.0, burned_percentage * 4.5), 2)

    mask_path = make_output_path("burned_mask")
    overlay_path = make_output_path("burned_overlay")
    save_mask(burned_mask, mask_path)
    save_rgb_image(overlay_mask(image, burned_mask, color=(255, 80, 0), alpha=0.50), overlay_path)

    result = {
        "burned_area_percentage": burned_percentage,
        "severity": severity,
        "severity_score": severity_score,
        "mask_image_url": public_output_url(mask_path),
        "overlay_image_url": public_output_url(overlay_path),
        "explanation": (
            "Burned area was estimated from dark char, brown scar, and low-vegetation RGB cues. "
            "For operational fire mapping, use Sentinel-2 or Landsat NIR/SWIR bands and compute NBR/dNBR thresholds."
        ),
        "input_url": stored.url,
    }

    record = create_analysis_record(
        db=db,
        analysis_type="fire",
        input_file=stored.url,
        result_json=result,
        output_files={"mask": result["mask_image_url"], "overlay": result["overlay_image_url"]},
    )
    return {"analysis_id": record.id, **result}

