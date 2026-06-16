from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.ml.indices import rgb_water_mask
from app.ml.segmentation_utils import clean_binary_mask, mask_percentage, risk_from_percentage
from app.services.image_service import align_pair, load_rgb_image
from app.services.record_service import create_analysis_record
from app.utils.file_utils import make_output_path, public_output_url, save_upload_file
from app.utils.visualization import overlay_mask, save_mask, save_rgb_image


def analyze_flood(before_image: UploadFile, after_image: UploadFile, db: Session) -> dict:
    before_stored = save_upload_file(before_image)
    after_stored = save_upload_file(after_image)

    before = load_rgb_image(before_stored.path)
    after = load_rgb_image(after_stored.path)
    before, after = align_pair(before, after)

    before_water = clean_binary_mask(rgb_water_mask(before), kernel_size=5)
    after_water = clean_binary_mask(rgb_water_mask(after), kernel_size=5)
    flooded_mask = clean_binary_mask(after_water & ~before_water, kernel_size=7)

    flooded_percentage = mask_percentage(flooded_mask)
    risk_level = risk_from_percentage(flooded_percentage, medium=5.0, high=15.0)

    mask_path = make_output_path("flood_mask")
    overlay_path = make_output_path("flood_overlay")
    save_mask(flooded_mask, mask_path)
    save_rgb_image(overlay_mask(after, flooded_mask, color=(0, 120, 255), alpha=0.48), overlay_path)

    result = {
        "flooded_area_percentage": flooded_percentage,
        "mask_image_url": public_output_url(mask_path),
        "overlay_image_url": public_output_url(overlay_path),
        "risk_level": risk_level,
        "explanation": (
            "Flood extent was estimated by comparing water-like regions in the before and after images. "
            "For RGB imagery, GeoVision AI uses OpenCV color segmentation and morphological cleanup; "
            "for production flood mapping, stack Sentinel-2 green/NIR bands and replace this fallback with NDWI/MNDWI."
        ),
        "input_url": after_stored.url,
        "before_url": before_stored.url,
    }

    record = create_analysis_record(
        db=db,
        analysis_type="flood",
        input_file=after_stored.url,
        second_input_file=before_stored.url,
        result_json=result,
        output_files={"mask": result["mask_image_url"], "overlay": result["overlay_image_url"]},
    )
    return {"analysis_id": record.id, **result}

