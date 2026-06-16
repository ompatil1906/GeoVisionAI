import cv2
import numpy as np


def clean_binary_mask(mask: np.ndarray, kernel_size: int = 5, iterations: int = 1) -> np.ndarray:
    binary = mask.astype(np.uint8)
    kernel = np.ones((kernel_size, kernel_size), dtype=np.uint8)
    opened = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel, iterations=iterations)
    closed = cv2.morphologyEx(opened, cv2.MORPH_CLOSE, kernel, iterations=iterations)
    return closed.astype(bool)


def mask_percentage(mask: np.ndarray) -> float:
    if mask.size == 0:
        return 0.0
    return round(float(mask.astype(bool).mean() * 100.0), 2)


def risk_from_percentage(value: float, medium: float, high: float) -> str:
    if value >= high:
        return "High"
    if value >= medium:
        return "Medium"
    return "Low"

