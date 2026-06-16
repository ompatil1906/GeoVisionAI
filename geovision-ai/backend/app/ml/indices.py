import cv2
import numpy as np


def normalized_difference(a: np.ndarray, b: np.ndarray, epsilon: float = 1e-6) -> np.ndarray:
    a_float = a.astype(np.float32)
    b_float = b.astype(np.float32)
    return (a_float - b_float) / (a_float + b_float + epsilon)


def rgb_water_mask(image: np.ndarray) -> np.ndarray:
    """RGB fallback water detector for demo imagery when NIR/SWIR bands are unavailable."""

    rgb = image.astype(np.float32) / 255.0
    red, green, blue = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
    hue, sat, value = hsv[:, :, 0], hsv[:, :, 1] / 255.0, hsv[:, :, 2] / 255.0

    blue_or_cyan = ((blue > red + 0.06) & (blue >= green - 0.03) & (sat > 0.12)) | (
        (hue > 78) & (hue < 108) & (sat > 0.10)
    )
    dark_smooth_water = (value < 0.38) & (sat < 0.55) & (blue >= red - 0.02)
    vegetation = (green > red + 0.08) & (green > blue + 0.05)
    bright_cloud_or_bare = (value > 0.78) & (sat < 0.18)

    return (blue_or_cyan | dark_smooth_water) & ~vegetation & ~bright_cloud_or_bare


def rgb_burn_mask(image: np.ndarray) -> np.ndarray:
    """RGB fallback burned-area detector for charred/brown low-vegetation regions."""

    hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
    hue, sat, value = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    red, green, blue = image[:, :, 0], image[:, :, 1], image[:, :, 2]

    char = (value < 95) & (sat < 120) & (blue < green + 25)
    brown_scar = (hue < 24) & (sat > 35) & (value < 165) & (red >= green - 8)
    vegetation = (green > red + 18) & (green > blue + 12)
    water_like = (blue > red + 20) & (blue > green - 5)

    return (char | brown_scar) & ~vegetation & ~water_like

