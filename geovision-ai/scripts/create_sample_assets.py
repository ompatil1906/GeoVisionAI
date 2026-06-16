from __future__ import annotations

import math
import random
import struct
import zlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SAMPLE_DIR = ROOT / "data" / "sample_images"
FRONTEND_PUBLIC = ROOT / "frontend" / "public"


Pixel = tuple[int, int, int]


def clamp(value: float) -> int:
    return max(0, min(255, int(value)))


class Canvas:
    def __init__(self, width: int, height: int, seed: int) -> None:
        self.width = width
        self.height = height
        self.rng = random.Random(seed)
        self.data = bytearray(width * height * 3)
        self._fill_base()

    def _fill_base(self) -> None:
        for y in range(self.height):
            for x in range(self.width):
                texture = self.rng.randint(-18, 18)
                wave = 10 * math.sin((x + y) / 58)
                self.set_pixel(x, y, (clamp(76 + texture + wave), clamp(126 + texture), clamp(68 + texture * 0.5)))

    def set_pixel(self, x: int, y: int, color: Pixel, alpha: float = 1.0) -> None:
        if x < 0 or y < 0 or x >= self.width or y >= self.height:
            return
        idx = (y * self.width + x) * 3
        if alpha >= 1:
            self.data[idx : idx + 3] = bytes(color)
            return
        inv = 1 - alpha
        self.data[idx] = clamp(self.data[idx] * inv + color[0] * alpha)
        self.data[idx + 1] = clamp(self.data[idx + 1] * inv + color[1] * alpha)
        self.data[idx + 2] = clamp(self.data[idx + 2] * inv + color[2] * alpha)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: Pixel, alpha: float = 1.0) -> None:
        for y in range(max(0, y0), min(self.height, y1)):
            for x in range(max(0, x0), min(self.width, x1)):
                self.set_pixel(x, y, color, alpha)

    def ellipse(self, x0: int, y0: int, x1: int, y1: int, color: Pixel, alpha: float = 1.0) -> None:
        cx = (x0 + x1) / 2
        cy = (y0 + y1) / 2
        rx = max(1, abs(x1 - x0) / 2)
        ry = max(1, abs(y1 - y0) / 2)
        for y in range(max(0, y0), min(self.height, y1)):
            for x in range(max(0, x0), min(self.width, x1)):
                if ((x - cx) ** 2 / rx**2) + ((y - cy) ** 2 / ry**2) <= 1:
                    self.set_pixel(x, y, color, alpha)

    def line(self, points: list[tuple[int, int]], color: Pixel, width: int, alpha: float = 1.0) -> None:
        radius = max(1, width // 2)
        for start, end in zip(points, points[1:]):
            x0, y0 = start
            x1, y1 = end
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            stride = max(1, radius // 3)
            for step in range(0, steps + 1, stride):
                t = step / steps
                x = round(x0 + (x1 - x0) * t)
                y = round(y0 + (y1 - y0) * t)
                self.rect(x - radius, y - radius, x + radius, y + radius, color, alpha)

    def save_png(self, path: Path) -> None:
        def chunk(kind: bytes, payload: bytes) -> bytes:
            return (
                struct.pack(">I", len(payload))
                + kind
                + payload
                + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
            )

        raw = bytearray()
        row_bytes = self.width * 3
        for y in range(self.height):
            raw.append(0)
            raw.extend(self.data[y * row_bytes : (y + 1) * row_bytes])

        png = (
            b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", self.width, self.height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(raw), level=6))
            + chunk(b"IEND", b"")
        )
        path.write_bytes(png)


def make_scene(seed: int, width: int = 900, height: int = 620, flood: bool = False, fire: bool = False, urban_change: bool = False) -> Canvas:
    canvas = Canvas(width, height, seed)
    sx, sy = width / 900, height / 620
    scale = lambda x, axis: int(x * (sx if axis == "x" else sy))

    canvas.line(
        [(scale(0, "x"), scale(210, "y")), (scale(220, "x"), scale(170, "y")), (scale(430, "x"), scale(215, "y")), (scale(660, "x"), scale(155, "y")), (scale(900, "x"), scale(205, "y"))],
        (38, 104, 142),
        scale(82, "y"),
        0.82,
    )
    canvas.line(
        [(scale(0, "x"), scale(500, "y")), (scale(180, "x"), scale(466, "y")), (scale(360, "x"), scale(493, "y")), (scale(550, "x"), scale(452, "y")), (scale(900, "x"), scale(480, "y"))],
        (94, 98, 102),
        scale(22, "y"),
        0.92,
    )
    canvas.line(
        [(scale(0, "x"), scale(500, "y")), (scale(180, "x"), scale(466, "y")), (scale(360, "x"), scale(493, "y")), (scale(550, "x"), scale(452, "y")), (scale(900, "x"), scale(480, "y"))],
        (218, 214, 185),
        max(2, scale(3, "y")),
        0.7,
    )

    for x in range(scale(520, "x"), scale(850, "x"), max(1, scale(46, "x"))):
        for y in range(scale(72, "y"), scale(255, "y"), max(1, scale(42, "y"))):
            shade = random.Random(seed + x * 3 + y).randint(-16, 18)
            canvas.rect(x, y, x + scale(28, "x"), y + scale(22, "y"), (clamp(151 + shade), clamp(156 + shade), clamp(152 + shade)), 0.92)

    for x in range(scale(70, "x"), scale(330, "x"), max(1, scale(38, "x"))):
        canvas.rect(x, scale(530, "y"), x + scale(22, "x"), scale(585, "y"), (82, 146, 74), 0.74)

    canvas.rect(scale(0, "x"), scale(425, "y"), scale(260, "x"), scale(620, "y"), (163, 132, 75), 0.38)
    canvas.rect(scale(655, "x"), scale(360, "y"), scale(900, "x"), scale(620, "y"), (171, 139, 79), 0.42)

    if flood:
        canvas.line(
            [(scale(70, "x"), scale(320, "y")), (scale(250, "x"), scale(280, "y")), (scale(470, "x"), scale(310, "y")), (scale(690, "x"), scale(280, "y")), (scale(900, "x"), scale(330, "y"))],
            (33, 135, 204),
            scale(96, "y"),
            0.72,
        )
        canvas.line(
            [(scale(60, "x"), scale(405, "y")), (scale(300, "x"), scale(388, "y")), (scale(590, "x"), scale(405, "y")), (scale(900, "x"), scale(390, "y"))],
            (42, 145, 208),
            scale(64, "y"),
            0.62,
        )

    if fire:
        canvas.ellipse(scale(350, "x"), scale(205, "y"), scale(650, "x"), scale(410, "y"), (42, 38, 32), 0.82)
        canvas.ellipse(scale(410, "x"), scale(250, "y"), scale(730, "x"), scale(485, "y"), (100, 58, 35), 0.62)
        canvas.ellipse(scale(500, "x"), scale(290, "y"), scale(610, "x"), scale(365, "y"), (220, 74, 30), 0.50)

    if urban_change:
        for x in range(scale(200, "x"), scale(430, "x"), max(1, scale(42, "x"))):
            for y in range(scale(80, "y"), scale(260, "y"), max(1, scale(42, "y"))):
                canvas.rect(x, y, x + scale(30, "x"), y + scale(25, "y"), (180, 186, 185), 0.9)
        canvas.line([(scale(170, "x"), scale(66, "y")), (scale(460, "x"), scale(310, "y"))], (112, 116, 120), scale(16, "y"), 0.95)

    return canvas


def main() -> None:
    SAMPLE_DIR.mkdir(parents=True, exist_ok=True)
    FRONTEND_PUBLIC.mkdir(parents=True, exist_ok=True)

    make_scene(4).save_png(SAMPLE_DIR / "before_scene.png")
    make_scene(4, flood=True).save_png(SAMPLE_DIR / "after_flood_scene.png")
    make_scene(8, fire=True).save_png(SAMPLE_DIR / "burned_area_scene.png")
    make_scene(4, urban_change=True).save_png(SAMPLE_DIR / "after_urban_change_scene.png")
    make_scene(12).save_png(SAMPLE_DIR / "land_cover_scene.png")
    make_scene(14, width=1600, height=1000, flood=True, urban_change=True).save_png(FRONTEND_PUBLIC / "satellite-hero.png")


if __name__ == "__main__":
    main()
