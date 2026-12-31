"""Render the command superstructure and the six ship views."""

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


preview = "preview" in sys.argv
for camera, file in [
    ("Beacon detail", "beacon"),
    ("Command tower", "tower"),
    ("Bridge", "bridge"),
    ("Sensor masts", "masts"),
]:
    render(
        camera,
        "/tmp/" + file + ".png" if preview else file + ".png",
        900 if preview else 1600,
        550 if preview else 1000,
        3 if preview else 14,
    )
if not preview:
    for view in ["Port", "Starboard", "Plan", "Stern", "Bow", "Ventral", "Overview"]:
        w, h = (600, 900) if view in ("Bow", "Stern") else (1200, 600)
        render(view, "tower-" + view.lower() + ".png", w, h, 8)
