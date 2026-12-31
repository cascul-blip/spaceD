"""Render the point-defense and the six ship views."""

import bpy
import sys
from pathlib import Path

s = bpy.context.scene
doc = Path(__file__).resolve().parents[2] / "docs/models/akizuki"


def render(camera, file, w, h, samples):
    s.camera = s.objects[camera]
    s.cycles.samples = samples
    s.render.resolution_x = w
    s.render.resolution_y = h
    s.render.filepath = str(doc / file)
    bpy.ops.render.render(write_still=True)


if "stills" in sys.argv:
    s.frame_set(1)
    render("PD Fore", "point-defense.png", 1440, 810, 12)
    render("PD Aft", "pd-aft.png", 1200, 675, 10)
    render("PD Waist", "pd-waist.png", 1200, 675, 10)
    for view in ["Port", "Starboard", "Bow", "Stern", "Plan", "Ventral"]:
        w, h = (600, 900) if view in ("Bow", "Stern") else (1200, 600)
        render(view, "pd-" + view.lower() + ".png", w, h, 6)
if "preview" in sys.argv or "clip" in sys.argv:
    s.render.dither_intensity = 0
    s.render.use_persistent_data = True
    s.cycles.use_animated_seed = False
    s.cycles.max_bounces = 1
    preview = "preview" in sys.argv
    for frame in ([1, 28, 69] if preview else range(1, 121)):
        s.frame_set(frame)
        render(
            "PD Fore",
            "/tmp/ak-pd-%03d.png" % frame,
            960,
            540,
            2 if preview else 3,
        )
