from pathlib import Path

import cv2
import numpy as np
from PIL import Image


def save_rgb_image(image: np.ndarray, path: Path) -> None:
    Image.fromarray(np.clip(image, 0, 255).astype(np.uint8)).save(path)


def save_mask(mask: np.ndarray, path: Path) -> None:
    image = (mask.astype(np.uint8) * 255) if mask.max() <= 1 else mask.astype(np.uint8)
    Image.fromarray(image).save(path)


def overlay_mask(
    image: np.ndarray,
    mask: np.ndarray,
    color: tuple[int, int, int],
    alpha: float = 0.45,
) -> np.ndarray:
    base = image.astype(np.float32)
    color_layer = np.zeros_like(base)
    color_layer[:, :] = np.array(color, dtype=np.float32)
    binary = mask.astype(bool)
    base[binary] = (1 - alpha) * base[binary] + alpha * color_layer[binary]
    return np.clip(base, 0, 255).astype(np.uint8)


def difference_heatmap(diff_gray: np.ndarray) -> np.ndarray:
    normalized = cv2.normalize(diff_gray, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    heatmap_bgr = cv2.applyColorMap(normalized, cv2.COLORMAP_INFERNO)
    return cv2.cvtColor(heatmap_bgr, cv2.COLOR_BGR2RGB)


def draw_mask_contours(image: np.ndarray, mask: np.ndarray, color: tuple[int, int, int]) -> np.ndarray:
    output = image.copy()
    contours, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(output, contours, -1, color, 2)
    return output

