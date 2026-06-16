import cv2
import numpy as np
from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.ml.segmentation_utils import clean_binary_mask, mask_percentage
from app.services.image_service import align_pair, load_rgb_image
from app.services.record_service import create_analysis_record
from app.utils.file_utils import make_output_path, public_output_url, save_upload_file
from app.utils.visualization import difference_heatmap, overlay_mask, save_rgb_image


def analyze_change(before_image: UploadFile, after_image: UploadFile, db: Session) -> dict:
    before_stored = save_upload_file(before_image)
    after_stored = save_upload_file(after_image)

    before = load_rgb_image(before_stored.path)
    after = load_rgb_image(after_stored.path)
    before, after = align_pair(before, after)

    diff = cv2.absdiff(before, after)
    gray = cv2.cvtColor(diff, cv2.COLOR_RGB2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    otsu_threshold, _ = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    threshold = max(25, int(otsu_threshold))
    change_mask = blurred > threshold
    change_mask = clean_binary_mask(change_mask, kernel_size=5, iterations=1)

    change_percentage = mask_percentage(change_mask)
    if change_percentage >= 25:
        category = "Severe"
    elif change_percentage >= 8:
        category = "Moderate"
    else:
        category = "Minor"

    heatmap_path = make_output_path("change_heatmap")
    overlay_path = make_output_path("change_overlay")
    save_rgb_image(difference_heatmap(gray), heatmap_path)
    save_rgb_image(overlay_mask(after, change_mask, color=(255, 20, 90), alpha=0.48), overlay_path)

    result = {
        "change_percentage": round(float(change_percentage), 2),
        "change_category": category,
        "heatmap_image_url": public_output_url(heatmap_path),
        "overlay_image_url": public_output_url(overlay_path),
        "explanation": (
            "Change detection aligns the two inputs, computes absolute pixel differences, applies adaptive thresholding, "
            "and cleans the result with morphology. This is a robust baseline for demos; production use should add "
            "co-registration, cloud masking, and multispectral change metrics."
        ),
        "input_url": after_stored.url,
        "before_url": before_stored.url,
    }

    record = create_analysis_record(
        db=db,
        analysis_type="change",
        input_file=after_stored.url,
        second_input_file=before_stored.url,
        result_json=result,
        output_files={"heatmap": result["heatmap_image_url"], "overlay": result["overlay_image_url"]},
    )
    return {"analysis_id": record.id, **result}

