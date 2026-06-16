from pathlib import Path

import cv2
import numpy as np
from PIL import Image

LAND_COVER_CLASSES = [
    "Forest",
    "Water",
    "Urban",
    "Agriculture",
    "Barren Land",
    "Road",
    "Residential",
    "Industrial",
]


class LandCoverPredictor:
    """Land-cover inference wrapper with a transparent heuristic fallback.

    If trained PyTorch weights are provided through LAND_COVER_WEIGHTS_PATH, this
    class can load a ResNet-style classifier. Without weights, it uses image
    statistics and classical CV cues so the application remains runnable.
    """

    def __init__(self, weights_path: str | None = None) -> None:
        self.weights_path = Path(weights_path) if weights_path else None
        self.model = None
        self.transforms = None
        self.device = "cpu"
        self._load_model_if_available()

    def _load_model_if_available(self) -> None:
        if not self.weights_path or not self.weights_path.exists():
            return

        try:
            import torch
            from torchvision import models, transforms
        except ImportError:
            return

        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        model = models.resnet18(weights=None)
        model.fc = torch.nn.Linear(model.fc.in_features, len(LAND_COVER_CLASSES))
        checkpoint = torch.load(self.weights_path, map_location=self.device)
        model.load_state_dict(checkpoint["model_state_dict"] if "model_state_dict" in checkpoint else checkpoint)
        model.eval().to(self.device)
        self.model = model
        self.transforms = transforms.Compose(
            [
                transforms.Resize((224, 224)),
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
            ]
        )

    def predict(self, image: np.ndarray) -> dict:
        if self.model is not None and self.transforms is not None:
            return self._predict_with_model(image)
        return self._predict_with_heuristics(image)

    def _predict_with_model(self, image: np.ndarray) -> dict:
        import torch

        pil_image = Image.fromarray(image.astype(np.uint8)).convert("RGB")
        tensor = self.transforms(pil_image).unsqueeze(0).to(self.device)
        with torch.no_grad():
            logits = self.model(tensor)
            probabilities = torch.softmax(logits, dim=1).cpu().numpy()[0]

        return self._format_probabilities(probabilities, "Prediction produced by trained ResNet weights.")

    def _predict_with_heuristics(self, image: np.ndarray) -> dict:
        resized = cv2.resize(image, (256, 256), interpolation=cv2.INTER_AREA)
        rgb = resized.astype(np.float32) / 255.0
        red, green, blue = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
        hsv = cv2.cvtColor(resized, cv2.COLOR_RGB2HSV)
        sat = hsv[:, :, 1].astype(np.float32) / 255.0
        val = hsv[:, :, 2].astype(np.float32) / 255.0

        green_index = np.mean(np.maximum(green - np.maximum(red, blue), 0))
        blue_index = np.mean(np.maximum(blue - np.maximum(red, green), 0))
        brown_index = np.mean((red > green * 0.95) & (green > blue * 0.85) & (val < 0.75))
        gray_fraction = np.mean((np.abs(red - green) < 0.06) & (np.abs(green - blue) < 0.06) & (val > 0.25))
        dark_fraction = np.mean(val < 0.25)
        edges = cv2.Canny(cv2.cvtColor(resized, cv2.COLOR_RGB2GRAY), 60, 160)
        edge_density = edges.mean() / 255.0
        vegetation_fraction = np.mean((green > red + 0.06) & (green > blue + 0.04))
        water_fraction = np.mean((blue > red + 0.08) & (blue >= green - 0.03) & (sat > 0.10))

        scores = {
            "Forest": 0.15 + 2.8 * vegetation_fraction + 1.5 * green_index - 0.4 * edge_density,
            "Water": 0.12 + 4.0 * water_fraction + 2.0 * blue_index - 0.5 * edge_density,
            "Urban": 0.12 + 2.0 * gray_fraction + 2.2 * edge_density,
            "Agriculture": 0.12 + 1.7 * vegetation_fraction + 0.8 * edge_density + 0.5 * sat.mean(),
            "Barren Land": 0.10 + 2.6 * brown_index + 0.8 * (1 - sat.mean()),
            "Road": 0.08 + 1.3 * gray_fraction + 1.7 * edge_density - 0.5 * vegetation_fraction,
            "Residential": 0.08 + 1.6 * edge_density + 0.9 * gray_fraction + 0.3 * brown_index,
            "Industrial": 0.08 + 1.8 * gray_fraction + 1.0 * dark_fraction + 1.2 * edge_density,
        }

        raw = np.array([max(scores[class_name], 0.01) for class_name in LAND_COVER_CLASSES], dtype=np.float32)
        probabilities = raw / raw.sum()
        explanation = (
            "Fallback CV mode used because trained land-cover weights were not found. "
            "The class is estimated from color, vegetation, water, texture, and edge-density cues. "
            "Train with EuroSAT and set LAND_COVER_WEIGHTS_PATH for production inference."
        )
        return self._format_probabilities(probabilities, explanation)

    @staticmethod
    def _format_probabilities(probabilities: np.ndarray, explanation: str) -> dict:
        ranked = probabilities.argsort()[::-1]
        top_3 = [
            {"class_name": LAND_COVER_CLASSES[index], "probability": round(float(probabilities[index]), 4)}
            for index in ranked[:3]
        ]
        top_index = int(ranked[0])
        return {
            "predicted_class": LAND_COVER_CLASSES[top_index],
            "confidence_score": round(float(probabilities[top_index]), 4),
            "top_3": top_3,
            "explanation": explanation,
        }

