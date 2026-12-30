"""Planar armor livery. Coordinates in metres, nose at +Y."""

from math import sin, cos, pi
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

size = 2048
rng = np.random.default_rng(1)
grain = rng.choice([0, -6, 4], (size, size, 1), p=[0.98, 0.01, 0.01])
image = Image.fromarray(np.clip(grain + [233, 225, 209], 0, 255).astype("uint8"))
draw = ImageDraw.Draw(image)
red = "#b52c26"
seam = "#9d9080"


def xy(x, y):
    return round(1024 + 90 * x), round(1024 - 90 * y)


def line(*points, color=seam, width=2):
    draw.line([xy(*p) for p in points], color, width)


for a in (3.82, 4.52):
    line((-a + 0.28, 2), (-a - 0.28, -2), color=red, width=39)
for side in (-1, 1):

    def trace(*pts, **kw):
        line(*[(side * x, y) for x, y in pts], **kw)

    trace(
        (2.25, 4.4), (2.65, 2.65), (3.42, 1.78), (3.55, 0.8), (4.1, 0.15), (5.8, -0.32)
    )
    trace((2, 2.2), (2.6, 1.7), (2.85, 0.6), (3.6, -0.25), (3.75, -2.4))
    trace((2, 1.7), (2.3, 0.4), (2.2, -0.8), (2.45, -1.05), (2.5, -4))
    trace((1, 1.15), (1.5, 0.35), (1.85, 0.35), (2.4, -0.35))
    trace((3, -2.3), (3.6, -4), (3.63, -5.6), (3.95, -6.5), (4.03, -9))
    trace((2.88, -3.85), (3.23, -4.25), (3.92, -4.25))
    trace((3, -7.7), (4.4, -7.5))
    trace((0.46, 7.65), (0.27, 7.25), (0.26, 6.1), (0.48, 5.5))
    trace((1.42, 4.1), (1.92, 3.75), (2.15, 3.12))
    trace((0.6, 9.1), (0, 8.85))
    for x, y in [(2.9, 1.85), (3.1, 0.2), (1.85, 3.25), (3.48, -4.8), (0.23, 6.6)]:
        trace(
            (x, y), (x + 0.11, y), (x + 0.11, y - 0.21), (x, y - 0.21), (x, y), width=1
        )
        for i in range(3):
            trace((x + 0.17, y - 0.045 * i), (x + 0.24, y - 0.045 * i), color="#554b42")
    for x, y in [(2.7, 1.15), (3.43, -5.1), (1.35, 3.8)]:
        trace((x, y), (x + 0.19, y), color=red, width=4)
        trace((x, y - 0.07), (x + 0.32, y - 0.07), color="#46433e", width=2)
        trace((x, y - 0.12), (x + 0.24, y - 0.12), color="#46433e", width=1)

for x in (-0.48, 0, 0.48):
    star = []
    for i in range(10):
        r = 0.225 if i % 2 == 0 else 0.1
        star.append(
            xy(x + sin(i * pi / 5) * r, 0.36 - abs(x) * 0.25 + cos(i * pi / 5) * r)
        )
    draw.polygon(star, "#d59837", outline="#7c491c", width=2)
image.save(Path(__file__).resolve().parents[1] / "armor.png")
