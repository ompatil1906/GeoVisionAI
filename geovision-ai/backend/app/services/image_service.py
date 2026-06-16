from pathlib import Path

import numpy as np
from PIL import Image


def load_rgb_image(path: Path) -> np.ndarray:
    if path.suffix.lower() in {".tif", ".tiff"}:
        try:
            return _load_raster_rgb(path)
        except Exception:
            pass

    image = Image.open(path).convert("RGB")
    return np.array(image)


def _load_raster_rgb(path: Path) -> np.ndarray:
    import rasterio

    with rasterio.open(path) as dataset:
        if dataset.count >= 3:
            indexes = [1, 2, 3]
            bands = dataset.read(indexes).astype(np.float32)
            rgb = np.moveaxis(bands, 0, -1)
        else:
            band = dataset.read(1).astype(np.float32)
            rgb = np.dstack([band, band, band])

    return normalize_to_uint8(rgb)


def normalize_to_uint8(image: np.ndarray) -> np.ndarray:
    image_float = image.astype(np.float32)
    output = np.zeros_like(image_float)
    for index in range(image_float.shape[2]):
        band = image_float[:, :, index]
        low, high = np.nanpercentile(band, [2, 98])
        if high <= low:
            output[:, :, index] = np.clip(band, 0, 255)
        else:
            output[:, :, index] = np.clip((band - low) * 255.0 / (high - low), 0, 255)
    return output.astype(np.uint8)


def align_pair(before: np.ndarray, after: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    if before.shape[:2] == after.shape[:2]:
        return before, after

    before_image = Image.fromarray(before)
    after_image = Image.fromarray(after)
    target_size = (min(before.shape[1], after.shape[1]), min(before.shape[0], after.shape[0]))
    before_resized = before_image.resize(target_size, Image.Resampling.BILINEAR)
    after_resized = after_image.resize(target_size, Image.Resampling.BILINEAR)
    return np.array(before_resized), np.array(after_resized)

